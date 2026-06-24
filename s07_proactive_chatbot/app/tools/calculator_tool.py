"""
s07_proactive_chatbot — Calculator Tool（AST 安全求值）
"""

import ast, math, operator as op, re
from typing import Any


class CalculatorTool:
    name = "calculator"
    description = "数学计算工具：支持加减乘除、乘方等基本运算"

    _SAFE_OPS: dict = {
        ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv,
        ast.FloorDiv: op.floordiv, ast.Mod: op.mod, ast.Pow: op.pow,
        ast.USub: op.neg, ast.UAdd: op.pos,
    }
    _SAFE_FUNCS = {"abs": abs, "round": round, "max": max, "min": min, "sqrt": math.sqrt, "pow": math.pow}

    @classmethod
    def match(cls, text: str) -> bool:
        return bool(re.search(r'[\d.]+', text) and re.search(r'[+\-*/%^]', text))

    @classmethod
    def extract_expression(cls, text: str) -> str:
        m = re.search(r'[\d.+\-*/%^()\s]+', text)
        return m.group().strip().replace('^', '**') if m else text

    @classmethod
    def execute(cls, expression: str) -> str:
        try:
            tree = ast.parse(expression.strip(), mode='eval')
            result = cls._eval_node(tree.body)
            if isinstance(result, float) and result == int(result): return str(int(result))
            return f"{result:.6g}" if isinstance(result, float) else str(result)
        except ZeroDivisionError: return "[计算错误] 不能除以零"
        except Exception as e: return f"[计算错误] {e}"

    @classmethod
    def _eval_node(cls, node: ast.AST) -> Any:
        if isinstance(node, ast.Constant): return node.value
        if isinstance(node, ast.BinOp):
            return cls._SAFE_OPS[type(node.op)](cls._eval_node(node.left), cls._eval_node(node.right))
        if isinstance(node, ast.UnaryOp):
            return cls._SAFE_OPS[type(node.op)](cls._eval_node(node.operand))
        if isinstance(node, ast.Call):
            fn = node.func.id if isinstance(node.func, ast.Name) else ""
            if fn in cls._SAFE_FUNCS:
                return cls._SAFE_FUNCS[fn](*[cls._eval_node(a) for a in node.args])
        raise ValueError(f"不支持: {type(node).__name__}")
