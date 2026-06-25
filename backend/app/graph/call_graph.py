"""
Call Graph Module

Builds and analyzes function call graphs for repositories.
Tracks function calls, method invocations, and execution flow.
"""

import networkx as nx
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
import ast
import os
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

@dataclass
class CallNode:
    """Represents a callable entity in the call graph"""
    node_id: str
    node_type: str  # 'function', 'method', 'constructor', 'external'
    name: str
    file_path: str
    line_number: int
    signature: str
    attributes: Dict[str, str]

@dataclass
class CallEdge:
    """Represents a function call relationship"""
    source_id: str
    target_id: str
    call_type: str  # 'direct', 'indirect', 'dynamic', 'recursive'
    line_number: int
    attributes: Dict[str, str]

class CallGraph:
    """Builds and analyzes function call graphs"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.node_index = {}  # node_id -> CallNode
        self.function_calls = defaultdict(list)  # caller -> [callee]
        self.call_sites = defaultdict(list)  # (file, line) -> call_info
        self.recursive_functions = set()

    def build_from_repository(self, repository_path: str) -> None:
        """
        Build call graph from a repository

        Args:
            repository_path: Path to the repository
        """
        logger.info(f"Building call graph for: {repository_path}")

        # Clear existing graph
        self._clear_graph()

        # Find all Python files
        python_files = self._find_python_files(repository_path)

        # Process each file
        for file_path in python_files:
            self._process_python_file(file_path)

        # Detect recursive calls
        self._detect_recursive_calls()

        logger.info(f"Call graph built: {len(self.graph.nodes())} nodes, {len(self.graph.edges())} edges")

    def _clear_graph(self) -> None:
        """Clear the current graph"""
        self.graph.clear()
        self.node_index.clear()
        self.function_calls.clear()
        self.call_sites.clear()
        self.recursive_functions.clear()

    def _find_python_files(self, base_path: str) -> List[str]:
        """Find all Python files in a directory"""
        python_files = []

        for root, _, files in os.walk(base_path):
            for file in files:
                if file.endswith('.py'):
                    python_files.append(os.path.join(root, file))

        return python_files

    def _process_python_file(self, file_path: str) -> None:
        """Process a single Python file and add to call graph"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()

            # Parse AST
            tree = ast.parse(source_code)

            # Analyze the AST
            self._analyze_ast(tree, file_path, source_code)

        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")

    def _analyze_ast(self, node: ast.AST, file_path: str, source_code: str, current_class: Optional[str] = None) -> None:
        """Recursively analyze AST nodes for function calls"""
        # Handle function definitions
        if isinstance(node, ast.FunctionDef):
            self._add_function_node(node, file_path, current_class)
            # Recurse into function body with current function as context
            for item in node.body:
                if isinstance(item, ast.AST):
                    self._analyze_ast(item, file_path, source_code, current_class or node.name)

        # Handle class definitions
        elif isinstance(node, ast.ClassDef):
            class_name = node.name
            # Recurse into class body
            for item in node.body:
                if isinstance(item, ast.AST):
                    self._analyze_ast(item, file_path, source_code, class_name)

        # Handle calls
        elif isinstance(node, ast.Call):
            self._analyze_call(node, file_path, current_class)

        # Recursively analyze child nodes
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self._analyze_ast(item, file_path, source_code, current_class)
            elif isinstance(value, ast.AST):
                self._analyze_ast(value, file_path, source_code, current_class)

    def _add_function_node(self, node: ast.FunctionDef, file_path: str, current_class: Optional[str] = None) -> None:
        """Add a function node to the call graph"""
        function_name = node.name
        node_id = self._get_function_node_id(file_path, function_name, current_class)

        # Check if function already exists
        if node_id in self.graph:
            return

        # Build signature
        args = [arg.arg for arg in node.args.args]
        signature = f"{function_name}({', '.join(args)})"

        # Determine node type
        if current_class:
            node_type = "method" if function_name != "__init__" else "constructor"
        else:
            node_type = "function"

        function_node = CallNode(
            node_id=node_id,
            node_type=node_type,
            name=function_name,
            file_path=file_path,
            line_number=node.lineno,
            signature=signature,
            attributes={
                "class": current_class or "None",
                "args": args,
                "returns": "None"  # Would analyze return type in real implementation
            }
        )

        self.graph.add_node(node_id, **function_node.__dict__)
        self.node_index[node_id] = function_node

    def _get_function_node_id(self, file_path: str, function_name: str, current_class: Optional[str] = None) -> str:
        """Generate a unique node ID for a function"""
        if current_class:
            return f"method:{file_path}:{current_class}:{function_name}"
        else:
            return f"function:{file_path}:{function_name}"

    def _analyze_call(self, node: ast.Call, file_path: str, current_class: Optional[str] = None) -> None:
        """Analyze function/method calls"""
        caller_id = None

        # Determine the caller (current function context)
        # In a real implementation, we'd track the current function context
        # For now, we'll use a simplified approach

        if isinstance(node.func, ast.Name):
            # Direct function call
            called_name = node.func.id
            call_type = "direct"

            # Try to find the called function in our graph
            target_node_id = self._find_function_node(called_name, file_path, current_class)

            if target_node_id:
                # Internal call
                self._add_call_relationship(file_path, node.lineno, target_node_id, call_type)
            else:
                # External call
                external_node_id = f"external:{called_name}"
                self._add_external_node(external_node_id, called_name, "function")
                self._add_call_relationship(file_path, node.lineno, external_node_id, call_type)

        elif isinstance(node.func, ast.Attribute):
            # Method call or attribute access
            if isinstance(node.func.value, ast.Name):
                obj_name = node.func.value.id
                method_name = node.func.attr
                called_name = f"{obj_name}.{method_name}"
                call_type = "method"

                # Try to find the method
                target_node_id = self._find_method_node(obj_name, method_name, file_path)

                if target_node_id:
                    # Internal method call
                    self._add_call_relationship(file_path, node.lineno, target_node_id, call_type)
                else:
                    # External method call
                    external_node_id = f"external:{called_name}"
                    self._add_external_node(external_node_id, called_name, "method")
                    self._add_call_relationship(file_path, node.lineno, external_node_id, call_type)

    def _find_function_node(self, function_name: str, file_path: str, current_class: Optional[str] = None) -> Optional[str]:
        """Find a function node in the graph"""
        # Look for exact match
        node_id = self._get_function_node_id(file_path, function_name, current_class)
        if node_id in self.graph:
            return node_id

        # Look for any match in the same file
        for existing_id in self.graph.nodes():
            if existing_id.endswith(f":{function_name}") and file_path in existing_id:
                return existing_id

        return None

    def _find_method_node(self, class_name: str, method_name: str, file_path: str) -> Optional[str]:
        """Find a method node in the graph"""
        # Look for method in the same file
        node_id = f"method:{file_path}:{class_name}:{method_name}"
        if node_id in self.graph:
            return node_id

        return None

    def _add_external_node(self, node_id: str, name: str, node_type: str) -> None:
        """Add an external function/method node"""
        if node_id not in self.graph:
            external_node = CallNode(
                node_id=node_id,
                node_type=f"external_{node_type}",
                name=name,
                file_path="<external>",
                line_number=1,
                signature=f"{name}(...)",
                attributes={"external": "true"}
            )
            self.graph.add_node(node_id, **external_node.__dict__)
            self.node_index[node_id] = external_node

    def _add_call_relationship(self, file_path: str, line_number: int, target_id: str, call_type: str) -> None:
        """Add a call relationship to the graph"""
        # For now, we'll use a simplified approach since we don't track caller context
        # In a real implementation, we'd have the actual caller node ID

        # Find potential callers in the same file
        potential_callers = []
        for node_id in self.graph.nodes():
            if node_id.startswith("function:") and file_path in node_id:
                potential_callers.append(node_id)
            elif node_id.startswith("method:") and file_path in node_id:
                potential_callers.append(node_id)

        # Add edges from potential callers to target
        for caller_id in potential_callers:
            edge = CallEdge(
                source_id=caller_id,
                target_id=target_id,
                call_type=call_type,
                line_number=line_number,
                attributes={"file": file_path}
            )
            self.graph.add_edge(caller_id, target_id, **edge.__dict__)
            self.function_calls[caller_id].append(target_id)

            # Track call site
            self.call_sites[(file_path, line_number)].append({
                "caller": caller_id,
                "callee": target_id,
                "type": call_type
            })

    def _detect_recursive_calls(self) -> None:
        """Detect recursive function calls"""
        for node_id in self.graph.nodes():
            if node_id in self.function_calls:
                called_functions = self.function_calls[node_id]
                if node_id in called_functions:
                    self.recursive_functions.add(node_id)

    def get_call_graph_stats(self) -> Dict[str, int]:
        """Get statistics about the call graph"""
        return {
            "total_nodes": len(self.graph.nodes()),
            "total_edges": len(self.graph.edges()),
            "function_nodes": sum(1 for n in self.graph.nodes() if n.startswith("function:")),
            "method_nodes": sum(1 for n in self.graph.nodes() if n.startswith("method:")),
            "external_nodes": sum(1 for n in self.graph.nodes() if n.startswith("external:")),
            "recursive_functions": len(self.recursive_functions),
            "call_sites": len(self.call_sites)
        }

    def find_callers(self, function_id: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Find callers of a specific function

        Args:
            function_id: Function ID to analyze
            max_depth: Maximum depth to traverse

        Returns:
            Dictionary of callers
        """
        if function_id not in self.graph:
            return {"error": "Function not found"}

        callers = {
            "direct": [],
            "transitive": [],
            "depth": 0
        }

        # Get direct callers
        if function_id in self.graph:
            predecessors = list(self.graph.predecessors(function_id))
            callers["direct"] = predecessors

            # Get transitive callers (up to max_depth)
            for depth in range(1, max_depth):
                new_callers = set()
                for caller in callers["direct"]:
                    if caller in self.graph:
                        new_callers.update(self.graph.predecessors(caller))

                if new_callers:
                    callers["transitive"].extend(new_callers)
                    callers["direct"].extend(new_callers)
                    callers["depth"] = depth
                else:
                    break

        return callers

    def find_callees(self, function_id: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Find functions called by a specific function

        Args:
            function_id: Function ID to analyze
            max_depth: Maximum depth to traverse

        Returns:
            Dictionary of callees
        """
        if function_id not in self.graph:
            return {"error": "Function not found"}

        callees = {
            "direct": [],
            "transitive": [],
            "depth": 0
        }

        # Get direct callees
        if function_id in self.graph:
            successors = list(self.graph.successors(function_id))
            callees["direct"] = successors

            # Get transitive callees (up to max_depth)
            for depth in range(1, max_depth):
                new_callees = set()
                for callee in callees["direct"]:
                    if callee in self.graph:
                        new_callees.update(self.graph.successors(callee))

                if new_callees:
                    callees["transitive"].extend(new_callees)
                    callees["direct"].extend(new_callees)
                    callees["depth"] = depth
                else:
                    break

        return callees

    def get_call_hierarchy(self, function_id: str) -> Dict[str, Any]:
        """
        Get the complete call hierarchy for a function

        Args:
            function_id: Function ID to analyze

        Returns:
            Call hierarchy information
        """
        if function_id not in self.graph:
            return {"error": "Function not found"}

        # Get the function node
        function_data = self.graph.nodes[function_id]
        function_node = CallNode(**function_data)

        # Find callers and callees
        callers = self.find_callers(function_id)
        callees = self.find_callees(function_id)

        # Check if recursive
        is_recursive = function_id in self.recursive_functions

        return {
            "function": {
                "id": function_id,
                "name": function_node.name,
                "type": function_node.node_type,
                "file": function_node.file_path,
                "line": function_node.line_number,
                "signature": function_node.signature,
                "is_recursive": is_recursive
            },
            "callers": {
                "direct": len(callers["direct"]),
                "transitive": len(callers["transitive"]),
                "total": len(callers["direct"]) + len(callers["transitive"]),
                "depth": callers["depth"]
            },
            "callees": {
                "direct": len(callees["direct"]),
                "transitive": len(callees["transitive"]),
                "total": len(callees["direct"]) + len(callees["transitive"]),
                "depth": callees["depth"]
            },
            "complexity": self._calculate_complexity(function_id, callers, callees)
        }

    def _calculate_complexity(self, function_id: str, callers: Dict[str, Any], callees: Dict[str, Any]) -> str:
        """Calculate complexity score for a function"""
        total_callers = len(callers["direct"]) + len(callers["transitive"])
        total_callees = len(callees["direct"]) + len(callees["transitive"])
        callers_depth = callers["depth"]
        callees_depth = callees["depth"]
        is_recursive = function_id in self.recursive_functions

        complexity_score = (total_callers * 0.3 +
                          total_callees * 0.4 +
                          callers_depth * 10 +
                          callees_depth * 15 +
                          (50 if is_recursive else 0))

        if complexity_score > 100:
            return "high"
        elif complexity_score > 50:
            return "medium"
        else:
            return "low"

    def find_entry_points(self) -> List[str]:
        """Find potential entry point functions (not called by others)"""
        entry_points = []

        for node_id in self.graph.nodes():
            if node_id.startswith("function:") or node_id.startswith("method:"):
                predecessors = list(self.graph.predecessors(node_id))
                if len(predecessors) == 0:
                    entry_points.append(node_id)

        return entry_points

    def find_critical_functions(self) -> List[Dict[str, Any]]:
        """Find critical functions based on call graph analysis"""
        critical_functions = []

        for node_id in self.graph.nodes():
            if node_id.startswith("function:") or node_id.startswith("method:"):
                callers = self.find_callers(node_id)
                callees = self.find_callees(node_id)
                complexity = self._calculate_complexity(node_id, callers, callees)

                if complexity == "high" or node_id in self.recursive_functions:
                    function_data = self.graph.nodes[node_id]
                    critical_functions.append({
                        "function_id": node_id,
                        "name": function_data["name"],
                        "type": function_data["node_type"],
                        "file": function_data["file_path"],
                        "complexity": complexity,
                        "is_recursive": node_id in self.recursive_functions,
                        "callers": len(callers["direct"]) + len(callers["transitive"]),
                        "callees": len(callees["direct"]) + len(callees["transitive"])
                    })

        # Sort by complexity and call count
        critical_functions.sort(key=lambda x: (x["callers"] + x["callees"]), reverse=True)

        return critical_functions

    def export_to_json(self) -> Dict[str, Any]:
        """Export call graph to JSON format"""
        return {
            "nodes": [self.graph.nodes[n] for n in self.graph.nodes()],
            "edges": [self.graph.edges[e] for e in self.graph.edges()],
            "stats": self.get_call_graph_stats(),
            "recursive_functions": list(self.recursive_functions)
        }

    def visualize_call_graph(self, output_file: str = "call_graph.html") -> None:
        """
        Visualize the call graph (simplified version)

        Args:
            output_file: Output file path
        """
        # Simple HTML visualization
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Call Graph Visualization</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .graph-stats {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .node {{ background: #e3f2fd; padding: 10px; margin: 5px; border-radius: 5px; }}
        .edge {{ background: #f5f5f5; padding: 8px; margin: 5px; border-radius: 3px; }}
        .recursive {{ background: #ffebee; border-left: 3px solid #f44336; }}
    </style>
</head>
<body>
    <h1>Call Graph Visualization</h1>

    <div class="graph-stats">
        <h2>Call Graph Statistics</h2>
        <p>Nodes: {self.get_call_graph_stats()['total_nodes']}</p>
        <p>Edges: {self.get_call_graph_stats()['total_edges']}</p>
        <p>Functions: {self.get_call_graph_stats()['function_nodes']}</p>
        <p>Methods: {self.get_call_graph_stats()['method_nodes']}</p>
        <p>Recursive Functions: {self.get_call_graph_stats()['recursive_functions']}</p>
        <p>Call Sites: {self.get_call_graph_stats()['call_sites']}</p>
    </div>

    <div class="graph-content">
        <h2>Graph Content</h2>
        <h3>Functions ({self.get_call_graph_stats()['function_nodes']})</h3>
        {''.join([f'<div class="node {'recursive' if node_id in self.recursive_functions else ''}"><strong>{node_id}</strong>: {self.graph.nodes[node_id]["name"]} ({self.graph.nodes[node_id]["signature"]})</div>' for node_id in self.graph.nodes() if node_id.startswith("function:")])}

        <h3>Methods ({self.get_call_graph_stats()['method_nodes']})</h3>
        {''.join([f'<div class="node {'recursive' if node_id in self.recursive_functions else ''}"><strong>{node_id}</strong>: {self.graph.nodes[node_id]["name"]} ({self.graph.nodes[node_id]["signature"]})</div>' for node_id in self.graph.nodes() if node_id.startswith("method:")])}

        <h3>Call Relationships (Sample)</h3>
        {''.join([f'<div class="edge"><strong>{source}</strong> calls {target}</div>' for source, target in list(self.graph.edges())[:20]])}
    </div>
</body>
</html>
"""

        with open(output_file, 'w') as f:
            f.write(html_content)

        logger.info(f"Call graph visualization saved to: {output_file}")