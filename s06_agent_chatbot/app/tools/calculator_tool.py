"""
s06_agent_chatbot — Calculator Tool

提供安全的数学表达式计算能力。
支持基本四则运算 + 幂运算，使用 Python AST 安全求值（禁止任意代码执行）。
"""

import ast
import math
import operator as op
from typing import Any


class CalculatorTool:
    """安全的数学表达式计算工具。

    支持的操作：+, -, *, /, //, %, **
    使用 AST 白名单方式求值，杜绝代码注入风险。
    """

    name: str = "calculator"
    description: str = "数学计算工具：支持加减乘除、乘方等基本运算，如 '128*37'、'(2+3)*5'"

    # AST 安全求值 —— 仅允许白名单中的操作符
    _SAFE_OPS: dict[type, Any] = {
        ast.Add: op.add,
        ast.Sub: op.sub,
        ast.Mult: op.mul,
        ast.Div: op.truediv,
        ast.FloorDiv: op.floordiv,
        ast.Mod: op.mod,
        ast.Pow: op.pow,
        ast.USub: op.neg,
        ast.UAdd: op.pos,
    }

    _SAFE_FUNCS: dict[str, Any] = {
        "abs": abs, "round": round, "max": max, "min": min,
        "sqrt": math.sqrt, "pow": math.pow,
    }

    @classmethod
    def match(cls, text: str) -> bool:
        """判断用户输入是否匹配计算意图。

        检测是否包含数学表达式特征（数字 + 运算符组合）。

        Args:
            text: 用户输入文本。

        Returns:
            bool: 是否应触发计算工具。
        """
        import re
        # 包含数字和至少一个运算符
        return bool(re.search(r'[\d.]+', text) and re.search(r'[+\-*/%^]', text))

    @classmethod
    def extract_expression(cls, text: str) -> str:
        """从用户输入中提取数学表达式。

        Args:
            text: 用户输入文本（如 "帮我算 128*37"）。

        Returns:
            str: 提取出的数学表达式（如 "128*37"）。
        """
        import re
        # 移除中文字符，保留数字和运算符
        # 匹配连续的数字/运算符/小数点/括号/空格
        match = re.search(r'[\d.+\-*/%^()\s]+', text)
        if match:
            expr = match.group().strip()
            # 将 ^ 替换为 **
            expr = expr.replace('^', '**')
            return expr
        return text

    @classmethod
    def execute(cls, expression: str) -> str:
        """安全求值数学表达式。

        Args:
            expression: 数学表达式字符串。

        Returns:
            str: 计算结果或错误提示。
        """
        try:
            tree = ast.parse(expression.strip(), mode='eval')
            result = cls._eval_node(tree.body)
            # 格式化结果
            if isinstance(result, float):
                if result == int(result):
                    return str(int(result))
                return f"{result:.6g}"
            return str(result)
        except ZeroDivisionError:
            return "[计算错误] 不能除以零"
        except (SyntaxError, TypeError, ValueError) as e:
            return f"[计算错误] 表达式无效: {e}"
        except Exception:
            return "[计算错误] 无法计算该表达式"

    @classmethod
    def _eval_node(cls, node: ast.AST) -> Any:
        """递归求值 AST 节点（白名单模式）。

        Args:
            node: AST 节点。

        Returns:
            Any: 求值结果。

        Raises:
            ValueError: 遇到非白名单节点时抛出。
        """
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.BinOp):
            left = cls._eval_node(node.left)
            right = cls._eval_node(node.right)
            op_type = type(node.op)
            if op_type in cls._SAFE_OPS:
                return cls._SAFE_OPS[op_type](left, right)
            raise ValueError(f"不支持的运算符: {op_type.__name__}")
        elif isinstance(node, ast.UnaryOp):
            operand = cls._eval_node(node.operand)
            op_type = type(node.op)
            if op_type in cls._SAFE_OPS:
                return cls._SAFE_OPS[op_type](operand)
            raise ValueError(f"不支持的一元运算符: {op_type.__name__}")
        elif isinstance(node, ast.Call):
            func_name = node.func.id if isinstance(node.func, ast.Name) else ""
            if func_name in cls._SAFE_FUNCS:
                args = [cls._eval_node(a) for a in node.args]
                return cls._SAFE_FUNCS[func_name](*args)
            raise ValueError(f"不支持的函数调用: {func_name}")
        else:
            raise ValueError(f"不支持的表达式类型: {type(node).__name__}")
