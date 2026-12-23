
import json

def main(body: str) -> dict:
    # 解析 HTTP 返回数据
    if isinstance(body, str):
        data = json.loads(body)
    else:
        data = body

    # 检查 Neo4j 错误
    if data.get("errors"):
        return {
            "context": "Neo4j 查询失败：" + json.dumps(
                data["errors"], ensure_ascii=False
            )
        }

    actors = []

    # 提取演员姓名
    for result in data.get("results", []):
        for item in result.get("data", []):
            row = item.get("row", [])
            if row and row[0]:
                actors.append(str(row[0]))

    # 去重
    actors = list(dict.fromkeys(actors))

    if actors:
        context = "查询到的演员名单：\n"
        context += "\n".join(
            f"{i + 1}. {name}"
            for i, name in enumerate(actors)
        )
    else:
        context = "没有找到相关演员记录。"

    return {
        "context": context
    }
