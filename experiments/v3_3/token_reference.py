"""Reference token counts (tiktoken) for the shared samples, and the error of the app's token estimates.

    .venv/bin/python experiments/v3_3/token_reference.py

Writes tests/fixtures/shared_samples.csv (text plus o200k_base / cl100k_base counts, so tests never need
tiktoken or the network) and experiments/v3_3/token_estimate_error.csv, and prints the summary.
"""
import csv
import re
import sys
from pathlib import Path

import tiktoken

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.tokens import estimate_tokens  # noqa: E402

SAMPLES = [
    "帮我写一封邮件给导师，说明我下周三要去开会，组会需要请假一次。",
    "用 Python 写一个函数，读取 CSV 文件并按月份汇总销售额，最后画一张折线图。",
    "一个袋子里有 3 个红球和 5 个蓝球，不放回地抽两次，两次都是红球的概率是多少？",
    "伯克利大学是哪一年建校的？",
    "甲说乙在说谎，乙说丙在说谎，丙说甲和乙都在说谎。请问谁说的是真话？",
    "把下面这段话翻译成英文：我们的产品下个月上线，欢迎大家试用并提出意见。",
    "Dockerfile 构建的时候 pip install 一直超时，怎么换成国内镜像源？",
    "请总结一下这篇文章的三个主要观点，每个观点不超过二十个字。",
    "Write a polite email to my landlord asking to fix the heating before the weekend.",
    "Why does my React component re-render every time the parent state changes?",
    "Solve for x: 3x^2 - 12x + 9 = 0, and explain each step.",
    "Who wrote One Hundred Years of Solitude, and when was it published?",
    "If all bloops are razzies and some razzies are lazzies, must some bloops be lazzies?",
    "Summarize the main trade-offs between SQL and NoSQL databases for a startup in five bullet points.",
    "Plan a three-day itinerary for Kyoto with temples, food markets and one day trip.",
    "Compute the monthly payment on a $350,000 mortgage at 6.5% interest over 30 years.",
    "帮我 debug 这段 JavaScript：fetch 返回的 JSON 里 user_id 总是 undefined。",
    "用 SQL 查询每个部门工资最高的员工，并说明 window function 的用法。",
    "解释一下 transformer 里的 attention 机制，用通俗的中文讲。",
    "这段 regex 为什么匹配不到 email 地址里的加号？pattern 是 ^[a-z0-9.]+@[a-z]+\\.com$",
]
CJK = re.compile(r"[　-〿㐀-䶿一-鿿豈-﫿＀-￯]")


def main():
    encodings = {name: tiktoken.get_encoding(name) for name in ("o200k_base", "cl100k_base")}
    rows = []
    for text in SAMPLES:
        row = {"text": text, **{name: len(encoding.encode(text)) for name, encoding in encodings.items()}}
        row["estimate"] = estimate_tokens(text)
        row["bytes_div_4"] = -(-len(text.encode()) // 4)  # the extension's old estimate
        row["lang"] = "zh" if CJK.search(text) else "en"
        rows.append(row)
    with (ROOT / "tests/fixtures/shared_samples.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["text", "o200k_base", "cl100k_base"])
        writer.writeheader()
        writer.writerows({key: row[key] for key in writer.fieldnames} for row in rows)
    with (ROOT / "experiments/v3_3/token_estimate_error.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("mean absolute percentage error against each tokenizer (20 samples):")
    for reference in encodings:
        for method in ("estimate", "bytes_div_4"):
            for lang in ("zh", "en", "all"):
                subset = [row for row in rows if lang == "all" or row["lang"] == lang]
                error = sum(abs(row[method] - row[reference]) / row[reference] for row in subset) / len(subset)
                print(f"  {reference:12} {method:12} {lang:3} n={len(subset):2}  MAPE {error:6.1%}")


if __name__ == "__main__":
    main()
