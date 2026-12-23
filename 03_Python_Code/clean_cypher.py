
import re


def main(text: str) -> dict:

    # 1. 检查输入
    if not text or not text.strip():
        raise ValueError("LLM 1 没有返回 Cypher 查询")

    content = text.strip()

    # 2. 删除模型思考内容
    content = re.sub(
        r"<think>[\s\S]*?</think>",
        "",
        content,
        flags=re.IGNORECASE
    )

    # 3. 删除 Markdown 代码块
    content = re.sub(
        r"```(?:cypher|sql)?",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = content.replace("```", "").strip()

    # 4. 必须以 MATCH 开始
    if not re.match(r"^MATCH\b", content, re.IGNORECASE):
        raise ValueError(
            "查询必须以 MATCH 开始，当前输出：" + content[:300]
        )

    cypher = content.strip()

    # 5. 删除末尾分号
    cypher = cypher.rstrip(";").strip()

    # 6. 禁止多条查询
    if ";" in cypher:
        raise ValueError("检测到多条查询或非法分号")

    # 7. 检查 RETURN
    if not re.search(r"\bRETURN\b", cypher, re.IGNORECASE):
        raise ValueError("Cypher 查询缺少 RETURN")

    # 8. 检查 LIMIT
    limit_match = re.search(
        r"\bLIMIT\s+(\d+)\s*$",
        cypher,
        re.IGNORECASE
    )

    if not limit_match:
        raise ValueError(
            "LIMIT 必须存在，并且必须位于查询末尾"
        )

    limit_value = int(limit_match.group(1))

    if limit_value > 20:
        raise ValueError("LIMIT 不能超过 20")

    # 9. 检查危险操作
    # 先去掉字符串内容，避免误判字符串中的关键词
    clean_query = re.sub(
        r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"",
        "''",
        cypher
    )

    forbidden = [
        "CREATE",
        "MERGE",
        "DELETE",
        "DETACH",
        "SET",
        "REMOVE",
        "DROP",
        "CALL",
        "LOAD",
        "ALTER",
        "GRANT",
        "DENY",
        "REVOKE"
    ]

    for keyword in forbidden:
        if re.search(
            r"\b" + re.escape(keyword) + r"\b",
            clean_query,
            re.IGNORECASE
        ):
            raise ValueError(
                "检测到禁止的操作：" + keyword
            )

    # 10. 检查查询不能为空
    if not cypher:
        raise ValueError("Cypher 查询为空")

    # 11. 输出
    return {
        "cypher": cypher
    }
