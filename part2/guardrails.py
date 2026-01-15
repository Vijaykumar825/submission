import ast
from typing import List, Any, Set


class GuardrailViolation(Exception):
    pass


class Guardrail:
    """
    checks code for things that shouldnt be there
    like external api calls, random stuff, etc
    """
    
    BAD_MODULES = {"requests", "urllib", "http", "aiohttp", "httpx"}
    RANDOM_FUNCS = {"random", "randint", "randrange", "choice", "shuffle"}
    
    def __init__(self):
        self.issues = []
    
    def static_analysis(self, code: str) -> List[str]:
        """scan code for prohibited patterns"""
        self.issues = []
        tree = ast.parse(code)
        
        for node in ast.walk(tree):
            # catch external api imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    mod = alias.name.split(".")[0]
                    if mod in self.BAD_MODULES:
                        self.issues.append(f"external api import: {alias.name}")
                    if mod == "random":
                        self.issues.append(f"random import: {alias.name}")
            
            if isinstance(node, ast.ImportFrom):
                if node.module:
                    mod = node.module.split(".")[0]
                    if mod in self.BAD_MODULES:
                        self.issues.append(f"external api import: {node.module}")
                    if mod == "random":
                        self.issues.append(f"random import: {node.module}")
            
            # catch random() calls
            if isinstance(node, ast.Call):
                name = self._get_func_name(node)
                if name in self.RANDOM_FUNCS:
                    self.issues.append(f"random call: {name}()")
                    
                # also check random.something()
                if isinstance(node.func, ast.Attribute):
                    if isinstance(node.func.value, ast.Name):
                        if node.func.value.id == "random":
                            self.issues.append(f"random call: random.{node.func.attr}()")
        
        if self.issues:
            raise GuardrailViolation("; ".join(self.issues))
        
        return self.issues
    
    def _get_func_name(self, node):
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
        return ""
    
    def check_hardcoded(self, code: str, allowed: Set[float] = None) -> List[str]:
        """look for magic numbers that shouldnt be there"""
        if allowed is None:
            allowed = set()
        
        issues = []
        tree = ast.parse(code)
        
        ok_values = {0, 0.0, 1, 1.0, 2, -1, -1.0}
        ok_values.update(allowed)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                if isinstance(node.value, (int, float)):
                    if node.value not in ok_values:
                        issues.append(f"hardcoded value: {node.value}")
        
        return issues
    
    def validate_input_schema(self, data: Any):
        """make sure input looks right"""
        if not isinstance(data, list):
            raise GuardrailViolation("input must be list")
        
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                raise GuardrailViolation(f"item {i} not a dict")
            
            fields = {
                "ticker": str,
                "raw_score": (int, float),
                "confidence": (int, float),
                "sector": str
            }
            
            for f, t in fields.items():
                if f not in item:
                    raise GuardrailViolation(f"item {i} missing {f}")
                if not isinstance(item[f], t):
                    raise GuardrailViolation(f"item {i} bad type for {f}")
            
            if not 0 <= item["confidence"] <= 1:
                raise GuardrailViolation(f"item {i} confidence out of range")
    
    def validate_output_schema(self, data: Any):
        """make sure output looks right"""
        if not isinstance(data, list):
            raise GuardrailViolation("output must be list")
        
        required = ["ticker", "final_score", "sector", "excluded", "exclusion_reason"]
        
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                raise GuardrailViolation(f"output {i} not dict")
            
            for f in required:
                if f not in item:
                    raise GuardrailViolation(f"output {i} missing {f}")
            
            if not isinstance(item["final_score"], (int, float)):
                raise GuardrailViolation(f"output {i} final_score not number")
            
            if not -3.0 <= item["final_score"] <= 3.0:
                raise GuardrailViolation(f"output {i} score out of bounds")
            
            if item["exclusion_reason"] is not None:
                if not isinstance(item["exclusion_reason"], str):
                    raise GuardrailViolation(f"output {i} exclusion_reason wrong type")
    
    def check_determinism(self, func, args, runs=3):
        """run function multiple times to check its consistent"""
        results = []
        for _ in range(runs):
            r = func(*args)
            results.append(str(r))
        
        if len(set(results)) != 1:
            raise GuardrailViolation("non-deterministic output detected")
        
        return True
