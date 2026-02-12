"""
Future Wallet - DAG Resolver
Dependency-aware execution order using topological sort.
"""

from typing import Dict, List, Set, Callable, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from collections import deque


class NodeType(Enum):
    """Types of execution nodes in the DAG."""
    INCOME = "income"
    EXPENSE = "expense"
    TAX = "tax"
    ASSET_YIELD = "asset_yield"
    ASSET_PURCHASE = "asset_purchase"
    ASSET_SALE = "asset_sale"
    LIABILITY_PAYMENT = "liability_payment"
    AUTO_LIQUIDATION = "auto_liquidation"
    CREDIT_UPDATE = "credit_update"
    CURRENCY_CONVERSION = "currency_conversion"
    BALANCE_CHECK = "balance_check"


@dataclass
class DAGNode:
    """Represents a node in the execution DAG."""
    node_id: str
    node_type: NodeType
    executor: Callable[[], Any]
    dependencies: Set[str] = field(default_factory=set)
    priority: int = 0  # Lower priority executes first (within same dependency level)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __lt__(self, other: 'DAGNode') -> bool:
        """Enable sorting by priority."""
        return self.priority < other.priority
    
    def __hash__(self) -> int:
        """Enable use in sets."""
        return hash(self.node_id)
    
    def __eq__(self, other: object) -> bool:
        """Enable equality comparison."""
        if not isinstance(other, DAGNode):
            return NotImplemented
        return self.node_id == other.node_id


class DAGResolver:
    """
    Dependency-aware execution resolver using topological sort.
    Ensures nodes execute in correct logical sequence.
    """
    
    def __init__(self) -> None:
        """Initialize the DAG resolver."""
        self.nodes: Dict[str, DAGNode] = {}
        self.execution_order: List[str] = []
        
    def add_node(self, node: DAGNode) -> None:
        """
        Add a node to the DAG.
        
        Args:
            node: DAGNode to add
        """
        self.nodes[node.node_id] = node
        
    def clear(self) -> None:
        """Clear all nodes from the DAG."""
        self.nodes.clear()
        self.execution_order.clear()
    
    def _detect_cycle(self) -> Optional[List[str]]:
        """
        Detect cycles in the DAG using DFS.
        
        Returns:
            List of node IDs forming a cycle, or None if no cycle
        """
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        parent: Dict[str, str] = {}
        
        def dfs(node_id: str) -> Optional[List[str]]:
            visited.add(node_id)
            rec_stack.add(node_id)
            
            node = self.nodes[node_id]
            for dep_id in node.dependencies:
                if dep_id not in self.nodes:
                    continue  # Skip missing dependencies (will be caught in resolve)
                    
                if dep_id not in visited:
                    parent[dep_id] = node_id
                    cycle = dfs(dep_id)
                    if cycle:
                        return cycle
                elif dep_id in rec_stack:
                    # Found cycle - reconstruct path
                    cycle = [dep_id]
                    current = node_id
                    while current != dep_id:
                        cycle.append(current)
                        current = parent.get(current)
                        if current is None:
                            break
                    cycle.append(dep_id)
                    return cycle[::-1]
            
            rec_stack.remove(node_id)
            return None
        
        for node_id in self.nodes:
            if node_id not in visited:
                cycle = dfs(node_id)
                if cycle:
                    return cycle
        
        return None
    
    def resolve(self) -> List[DAGNode]:
        """
        Resolve execution order using topological sort (Kahn's algorithm).
        
        Returns:
            List of DAGNodes in execution order
            
        Raises:
            ValueError: If DAG contains cycles or missing dependencies
        """
        # Check for cycles first
        cycle = self._detect_cycle()
        if cycle:
            raise ValueError(f"DAG contains cycle: {' -> '.join(cycle)}")
        
        # Calculate in-degree for each node
        in_degree: Dict[str, int] = {node_id: 0 for node_id in self.nodes}
        
        for node_id, node in self.nodes.items():
            for dep_id in node.dependencies:
                if dep_id not in self.nodes:
                    raise ValueError(
                        f"Node '{node_id}' depends on missing node '{dep_id}'"
                    )
                in_degree[node_id] += 1
        
        # Find all nodes with no dependencies (in-degree = 0)
        queue = deque(
            sorted(
                [node_id for node_id, degree in in_degree.items() if degree == 0],
                key=lambda nid: self.nodes[nid].priority
            )
        )
        
        execution_order: List[DAGNode] = []
        
        # Process nodes in topological order
        while queue:
            # Get nodes with same priority level
            current_priority = self.nodes[queue[0]].priority if queue else float('inf')
            same_priority_nodes = []
            
            while queue and self.nodes[queue[0]].priority == current_priority:
                same_priority_nodes.append(queue.popleft())
            
            # Sort by node_id for determinism within same priority
            same_priority_nodes.sort()
            
            for node_id in same_priority_nodes:
                node = self.nodes[node_id]
                execution_order.append(node)
                
                # Reduce in-degree of dependent nodes
                for other_id, other_node in self.nodes.items():
                    if node_id in other_node.dependencies:
                        in_degree[other_id] -= 1
                        if in_degree[other_id] == 0:
                            # Insert in priority order
                            inserted = False
                            for i, queued_id in enumerate(queue):
                                if self.nodes[other_id].priority < self.nodes[queued_id].priority:
                                    queue.insert(i, other_id)
                                    inserted = True
                                    break
                            if not inserted:
                                queue.append(other_id)
        
        # Check if all nodes were processed
        if len(execution_order) != len(self.nodes):
            unprocessed = set(self.nodes.keys()) - {n.node_id for n in execution_order}
            raise ValueError(f"DAG resolution failed. Unprocessed nodes: {unprocessed}")
        
        self.execution_order = [n.node_id for n in execution_order]
        return execution_order
    
    def execute(self) -> List[Any]:
        """
        Execute all nodes in resolved order.
        
        Returns:
            List of execution results
        """
        if not self.execution_order:
            self.resolve()
        
        results = []
        for node_id in self.execution_order:
            node = self.nodes[node_id]
            result = node.executor()
            results.append(result)
        
        return results
    
    def get_execution_order(self) -> List[str]:
        """
        Get the execution order as list of node IDs.
        
        Returns:
            List of node IDs in execution order
        """
        if not self.execution_order:
            self.resolve()
        return self.execution_order.copy()
    
    def visualize(self) -> str:
        """
        Create a text visualization of the DAG execution order.
        
        Returns:
            String representation of execution order
        """
        if not self.execution_order:
            self.resolve()
        
        lines = ["DAG Execution Order:", "=" * 50]
        for i, node_id in enumerate(self.execution_order, 1):
            node = self.nodes[node_id]
            deps = ", ".join(sorted(node.dependencies)) if node.dependencies else "None"
            lines.append(
                f"{i:3d}. [{node.node_type.value:20s}] {node_id:30s} "
                f"(deps: {deps})"
            )
        lines.append("=" * 50)
        
        return "\n".join(lines)
