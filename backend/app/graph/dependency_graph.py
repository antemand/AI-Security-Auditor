"""
Dependency Graph Module

Builds and analyzes dependency graphs for repositories.
Uses NetworkX for graph analysis and visualization.
"""

import networkx as nx
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
import ast
import os
import json
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

@dataclass
class GraphNode:
    """Represents a node in the dependency graph"""
    node_id: str
    node_type: str  # 'file', 'function', 'class', 'module', 'package'
    name: str
    file_path: str
    line_number: int
    attributes: Dict[str, str]

@dataclass
class GraphEdge:
    """Represents an edge in the dependency graph"""
    source_id: str
    target_id: str
    edge_type: str  # 'imports', 'calls', 'uses', 'depends_on', 'extends'
    attributes: Dict[str, str]

class DependencyGraph:
    """Builds and analyzes dependency graphs for Python repositories"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.node_index = {}  # node_id -> GraphNode
        self.file_nodes = {}  # file_path -> node_id
        self.function_nodes = {}  # (file_path, function_name) -> node_id
        self.class_nodes = {}  # (file_path, class_name) -> node_id
        self.import_relationships = defaultdict(list)
        self.call_relationships = defaultdict(list)

    def build_from_repository(self, repository_path: str) -> None:
        """
        Build dependency graph from a repository

        Args:
            repository_path: Path to the repository
        """
        logger.info(f"Building dependency graph for: {repository_path}")

        # Clear existing graph
        self._clear_graph()

        # Find all Python files
        python_files = self._find_python_files(repository_path)

        # Process each file
        for file_path in python_files:
            self._process_python_file(file_path)

        logger.info(f"Graph built: {len(self.graph.nodes())} nodes, {len(self.graph.edges())} edges")

    def _clear_graph(self) -> None:
        """Clear the current graph"""
        self.graph.clear()
        self.node_index.clear()
        self.file_nodes.clear()
        self.function_nodes.clear()
        self.class_nodes.clear()
        self.import_relationships.clear()
        self.call_relationships.clear()

    def _find_python_files(self, base_path: str) -> List[str]:
        """Find all Python files in a directory"""
        python_files = []

        for root, _, files in os.walk(base_path):
            for file in files:
                if file.endswith('.py'):
                    python_files.append(os.path.join(root, file))

        return python_files

    def _process_python_file(self, file_path: str) -> None:
        """Process a single Python file and add to graph"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()

            # Parse AST
            tree = ast.parse(source_code)

            # Add file node
            file_node = self._add_file_node(file_path)

            # Analyze imports
            self._analyze_imports(tree, file_node.node_id, file_path)

            # Analyze classes and functions
            self._analyze_ast(tree, file_node.node_id, file_path, source_code)

        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")

    def _add_file_node(self, file_path: str) -> GraphNode:
        """Add a file node to the graph"""
        relative_path = os.path.relpath(file_path, os.path.dirname(file_path))
        node_id = f"file:{file_path}"

        node = GraphNode(
            node_id=node_id,
            node_type="file",
            name=os.path.basename(file_path),
            file_path=file_path,
            line_number=1,
            attributes={
                "path": file_path,
                "relative_path": relative_path,
                "extension": ".py"
            }
        )

        self.graph.add_node(node_id, **node.__dict__)
        self.node_index[node_id] = node
        self.file_nodes[file_path] = node_id

        return node

    def _analyze_imports(self, tree: ast.AST, file_node_id: str, file_path: str) -> None:
        """Analyze import statements in AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self._add_import_relationship(file_node_id, alias.name, alias.asname or alias.name, "module")

            elif isinstance(node, ast.ImportFrom):
                module = node.module
                for alias in node.names:
                    full_name = f"{module}.{alias.name}" if node.level == 0 else alias.name
                    self._add_import_relationship(file_node_id, full_name, alias.asname or alias.name, "module")

    def _add_import_relationship(self, source_node_id: str, imported_name: str, alias: str, import_type: str) -> None:
        """Add an import relationship to the graph"""
        # Create a node for the imported module
        import_node_id = f"import:{imported_name}"

        if import_node_id not in self.graph:
            import_node = GraphNode(
                node_id=import_node_id,
                node_type="import",
                name=imported_name,
                file_path="<external>",
                line_number=1,
                attributes={
                    "import_type": import_type,
                    "alias": alias
                }
            )
            self.graph.add_node(import_node_id, **import_node.__dict__)
            self.node_index[import_node_id] = import_node

        # Add edge from source file to imported module
        edge = GraphEdge(
            source_id=source_node_id,
            target_id=import_node_id,
            edge_type="imports",
            attributes={"type": import_type}
        )

        self.graph.add_edge(source_node_id, import_node_id, **edge.__dict__)
        self.import_relationships[source_node_id].append(import_node_id)

    def _analyze_ast(self, node: ast.AST, parent_node_id: str, file_path: str, source_code: str) -> None:
        """Recursively analyze AST nodes"""
        # Handle function definitions
        if isinstance(node, ast.FunctionDef):
            self._add_function_node(node, parent_node_id, file_path)

        # Handle class definitions
        elif isinstance(node, ast.ClassDef):
            self._add_class_node(node, parent_node_id, file_path)

        # Handle method definitions (functions inside classes)
        elif isinstance(node, ast.FunctionDef) and isinstance(parent_node_id, str) and parent_node_id.startswith("class:"):
            self._add_function_node(node, parent_node_id, file_path)

        # Handle calls
        elif isinstance(node, ast.Call):
            self._analyze_call(node, parent_node_id, file_path)

        # Recursively analyze child nodes
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self._analyze_ast(item, parent_node_id, file_path, source_code)
            elif isinstance(value, ast.AST):
                self._analyze_ast(value, parent_node_id, file_path, source_code)

    def _add_function_node(self, node: ast.FunctionDef, parent_node_id: str, file_path: str) -> None:
        """Add a function node to the graph"""
        function_name = node.name
        node_id = f"function:{file_path}:{function_name}"

        # Check if function already exists
        if node_id in self.graph:
            return

        function_node = GraphNode(
            node_id=node_id,
            node_type="function",
            name=function_name,
            file_path=file_path,
            line_number=node.lineno,
            attributes={
                "parent": parent_node_id,
                "args": [arg.arg for arg in node.args.args],
                "returns": "None"  # Would analyze return type in real implementation
            }
        )

        self.graph.add_node(node_id, **function_node.__dict__)
        self.node_index[node_id] = function_node
        self.function_nodes[(file_path, function_name)] = node_id

        # Add edge from parent to function
        edge = GraphEdge(
            source_id=parent_node_id,
            target_id=node_id,
            edge_type="contains",
            attributes={"type": "function"}
        )
        self.graph.add_edge(parent_node_id, node_id, **edge.__dict__)

    def _add_class_node(self, node: ast.ClassDef, parent_node_id: str, file_path: str) -> None:
        """Add a class node to the graph"""
        class_name = node.name
        node_id = f"class:{file_path}:{class_name}"

        # Check if class already exists
        if node_id in self.graph:
            return

        class_node = GraphNode(
            node_id=node_id,
            node_type="class",
            name=class_name,
            file_path=file_path,
            line_number=node.lineno,
            attributes={
                "parent": parent_node_id,
                "bases": [base.id if isinstance(base, ast.Name) else str(base) for base in node.bases]
            }
        )

        self.graph.add_node(node_id, **class_node.__dict__)
        self.node_index[node_id] = class_node
        self.class_nodes[(file_path, class_name)] = node_id

        # Add edge from parent to class
        edge = GraphEdge(
            source_id=parent_node_id,
            target_id=node_id,
            edge_type="contains",
            attributes={"type": "class"}
        )
        self.graph.add_edge(parent_node_id, node_id, **edge.__dict__)

        # Add inheritance relationships
        for base in node.bases:
            if isinstance(base, ast.Name):
                base_class_id = f"class:{file_path}:{base.id}"
                if base_class_id in self.graph:
                    inheritance_edge = GraphEdge(
                        source_id=node_id,
                        target_id=base_class_id,
                        edge_type="extends",
                        attributes={"type": "inheritance"}
                    )
                    self.graph.add_edge(node_id, base_class_id, **inheritance_edge.__dict__)

    def _analyze_call(self, node: ast.Call, parent_node_id: str, file_path: str) -> None:
        """Analyze function/method calls"""
        if isinstance(node.func, ast.Name):
            # Direct function call
            called_name = node.func.id
            self._add_call_relationship(parent_node_id, called_name, "function")

        elif isinstance(node.func, ast.Attribute):
            # Method call or attribute access
            if isinstance(node.func.value, ast.Name):
                obj_name = node.func.value.id
                method_name = node.func.attr
                called_name = f"{obj_name}.{method_name}"
                self._add_call_relationship(parent_node_id, called_name, "method")

    def _add_call_relationship(self, source_node_id: str, called_name: str, call_type: str) -> None:
        """Add a call relationship to the graph"""
        # For now, just track the relationship
        # In a full implementation, we'd create nodes for called functions
        self.call_relationships[source_node_id].append({
            "called": called_name,
            "type": call_type
        })

    def get_graph_stats(self) -> Dict[str, int]:
        """Get statistics about the dependency graph"""
        return {
            "total_nodes": len(self.graph.nodes()),
            "total_edges": len(self.graph.edges()),
            "file_nodes": len(self.file_nodes),
            "function_nodes": len(self.function_nodes),
            "class_nodes": len(self.class_nodes),
            "import_relationships": len(self.import_relationships),
            "call_relationships": len(self.call_relationships)
        }

    def find_dependencies(self, node_id: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Find dependencies for a specific node

        Args:
            node_id: Node ID to analyze
            max_depth: Maximum depth to traverse

        Returns:
            Dictionary of dependencies
        """
        if node_id not in self.graph:
            return {"error": "Node not found"}

        dependencies = {
            "direct": [],
            "transitive": [],
            "depth": 0
        }

        # Get direct dependencies
        if node_id in self.graph:
            successors = list(self.graph.successors(node_id))
            dependencies["direct"] = successors

            # Get transitive dependencies (up to max_depth)
            for depth in range(1, max_depth):
                new_deps = set()
                for dep in dependencies["direct"]:
                    if dep in self.graph:
                        new_deps.update(self.graph.successors(dep))

                if new_deps:
                    dependencies["transitive"].extend(new_deps)
                    dependencies["direct"].extend(new_deps)
                    dependencies["depth"] = depth
                else:
                    break

        return dependencies

    def find_dependents(self, node_id: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Find dependents for a specific node

        Args:
            node_id: Node ID to analyze
            max_depth: Maximum depth to traverse

        Returns:
            Dictionary of dependents
        """
        if node_id not in self.graph:
            return {"error": "Node not found"}

        dependents = {
            "direct": [],
            "transitive": [],
            "depth": 0
        }

        # Get direct dependents
        if node_id in self.graph:
            predecessors = list(self.graph.predecessors(node_id))
            dependents["direct"] = predecessors

            # Get transitive dependents (up to max_depth)
            for depth in range(1, max_depth):
                new_deps = set()
                for dep in dependents["direct"]:
                    if dep in self.graph:
                        new_deps.update(self.graph.predecessors(dep))

                if new_deps:
                    dependents["transitive"].extend(new_deps)
                    dependents["direct"].extend(new_deps)
                    dependents["depth"] = depth
                else:
                    break

        return dependents

    def get_impact_analysis(self, node_id: str) -> Dict[str, Any]:
        """
        Perform impact analysis for a node (what would be affected if this changes)

        Args:
            node_id: Node ID to analyze

        Returns:
            Impact analysis results
        """
        if node_id not in self.graph:
            return {"error": "Node not found"}

        # Get the node
        node_data = self.graph.nodes[node_id]
        node = GraphNode(**node_data)

        # Find dependents
        dependents = self.find_dependents(node_id)

        # Analyze impact
        impact = {
            "node": {
                "id": node_id,
                "type": node.node_type,
                "name": node.name,
                "file": node.file_path
            },
            "direct_impact": len(dependents["direct"]),
            "transitive_impact": len(dependents["transitive"]),
            "total_impact": len(dependents["direct"]) + len(dependents["transitive"]),
            "impact_depth": dependents["depth"],
            "criticality": self._calculate_criticality(node, dependents)
        }

        return impact

    def _calculate_criticality(self, node: GraphNode, dependents: Dict[str, Any]) -> str:
        """Calculate criticality score based on impact"""
        total_impact = len(dependents["direct"]) + len(dependents["transitive"])
        depth = dependents["depth"]

        if total_impact > 20 or depth > 3:
            return "critical"
        elif total_impact > 10 or depth > 2:
            return "high"
        elif total_impact > 5 or depth > 1:
            return "medium"
        else:
            return "low"

    def export_to_json(self) -> Dict[str, Any]:
        """Export graph to JSON format"""
        return {
            "nodes": [self.graph.nodes[n] for n in self.graph.nodes()],
            "edges": [self.graph.edges[e] for e in self.graph.edges()],
            "stats": self.get_graph_stats()
        }

    def visualize_graph(self, output_file: str = "dependency_graph.html") -> None:
        """
        Visualize the dependency graph (simplified version)

        Args:
            output_file: Output file path
        """
        # In a real implementation, this would use pyvis or similar
        # For now, we'll create a simple HTML representation
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Dependency Graph Visualization</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .graph-stats {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .node {{ background: #e3f2fd; padding: 10px; margin: 5px; border-radius: 5px; }}
        .edge {{ background: #f5f5f5; padding: 8px; margin: 5px; border-radius: 3px; }}
    </style>
</head>
<body>
    <h1>Dependency Graph Visualization</h1>

    <div class="graph-stats">
        <h2>Graph Statistics</h2>
        <p>Nodes: {self.get_graph_stats()['total_nodes']}</p>
        <p>Edges: {self.get_graph_stats()['total_edges']}</p>
        <p>Files: {self.get_graph_stats()['file_nodes']}</p>
        <p>Functions: {self.get_graph_stats()['function_nodes']}</p>
        <p>Classes: {self.get_graph_stats()['class_nodes']}</p>
    </div>

    <div class="graph-content">
        <h2>Graph Content</h2>
        <h3>Nodes ({len(self.graph.nodes())})</h3>
        {''.join([f'<div class="node"><strong>{node_id}</strong>: {self.graph.nodes[node_id]["node_type"]} - {self.graph.nodes[node_id]["name"]}</div>' for node_id in list(self.graph.nodes())[:20]])}

        <h3>Edges ({len(self.graph.edges())})</h3>
        {''.join([f'<div class="edge"><strong>{source}</strong> -> {target}</strong>: {self.graph.edges[edge]["edge_type"]}</div>' for edge in list(self.graph.edges())[:20]])}
    </div>
</body>
</html>
"""

        with open(output_file, 'w') as f:
            f.write(html_content)

        logger.info(f"Graph visualization saved to: {output_file}")