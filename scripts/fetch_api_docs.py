#!/usr/bin/env python3
"""
爬取并解析所有物流 API 文档，生成结构化 JSON 文件
"""

import subprocess
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

BASE_URL = "http://47.115.60.18/api/doc"

# 27 个源文档页面；当前规范目录的公开 catalog 包含 26 个可用 API。
API_NAMES = [
    "createOrder", "createFbaOrder", "label", "Express", "delete",
    "waybillnumber", "pageOrders", "orderAnnexs", "orderRecSheets",
    "searchChannelPrice", "orderAmt", "orderVolume", "orderPickup",
    "equipReceipt", "uploadBoxPicture", "channel", "insurance",
    "productType", "declareType", "destination", "currency",
    "termsofsalecode", "exportreasoncode", "track", "price",
    "dataPush", "receivePlatformData"
]


def fetch_html(api_name):
    """使用 curl 获取 API 文档 HTML"""
    url = f"{BASE_URL}?api={api_name}"
    try:
        result = subprocess.run(
            ["curl", "-s", url],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout
    except Exception as e:
        print(f"Error fetching {api_name}: {e}")
        return None


def parse_api_doc(html, api_name):
    """解析 HTML 提取结构化数据"""
    soup = BeautifulSoup(html, 'html.parser')

    api_spec = {
        "api_name": api_name,
        "display_name": "",
        "description": "",
        "important_notes": [],
        "endpoints": [],
        "method": "",
        "request_params": [],
        "response_fields": [],
        "request_example": "",
        "response_example": ""
    }

    try:
        # 1. 提取 API 显示名称
        api_title = soup.find('div', class_='apiname')
        if api_title:
            api_spec["display_name"] = api_title.get_text(strip=True)

        # 2. 提取接口说明
        card_bodies = soup.find_all('div', class_='layui-card-body')
        if card_bodies:
            first_card = card_bodies[0]

            # 接口说明
            divs = first_card.find_all('div', recursive=False)
            for div in divs:
                text = div.get_text(strip=True)
                if text and not text.startswith('接口地址') and not text.startswith('请求方式'):
                    if '重要提示' in text or '注意' in text:
                        api_spec["important_notes"].append(text)
                    elif api_spec["description"] == "":
                        api_spec["description"] = text

            # 接口地址
            for div in divs:
                text = div.get_text()
                if '接口地址' in text or 'http://' in text:
                    # 提取所有 URL
                    urls = re.findall(r'(http://[^\s<]+)', str(div))
                    for url in urls:
                        # 提取说明
                        url_desc = ""
                        url_note = ""
                        b_tag = div.find('b')
                        if b_tag and url in str(b_tag):
                            # 找前面的文本作为描述
                            prev_text = b_tag.find_previous_sibling(text=True)
                            if prev_text:
                                url_desc = prev_text.strip().rstrip('：').strip()

                        # 提取注意事项
                        span_tag = div.find('span', style=re.compile('color:red'))
                        if span_tag:
                            url_note = span_tag.get_text(strip=True)

                        api_spec["endpoints"].append({
                            "url": url.rstrip(','),
                            "description": url_desc,
                            "note": url_note
                        })

            # 请求方式
            for div in divs:
                text = div.get_text()
                if '请求方式' in text:
                    method_match = re.search(r'(GET|POST|PUT|DELETE)', text)
                    if method_match:
                        api_spec["method"] = method_match.group(1)

        # 3. 提取请求参数表格
        param_table = None
        for card in soup.find_all('div', class_='layui-card'):
            header = card.find('div', class_='layui-card-header')
            if header and '请求参数' in header.get_text():
                param_table = card.find('table')
                break

        if param_table:
            rows = param_table.find_all('tr')[1:]  # 跳过表头
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 4:
                    # 计算缩进层级
                    first_col = cols[0]
                    level = 0
                    for child in first_col.children:
                        if child.name == 'td':
                            level += 1

                    field_name = cols[-4].get_text(strip=True) if len(cols) >= 4 else ""
                    field_type = cols[-3].get_text(strip=True) if len(cols) >= 3 else ""
                    field_length = cols[-2].get_text(strip=True) if len(cols) >= 2 else ""
                    is_required = cols[-1].get_text(strip=True) if len(cols) >= 1 else ""
                    description = cols[-1].get_text(strip=True) if len(cols) > 4 else ""

                    # 更准确的提取
                    all_cols = [td.get_text(strip=True) for td in cols]
                    if len(all_cols) >= 7:
                        field_name = all_cols[2]
                        field_type = all_cols[3]
                        field_length = all_cols[4]
                        is_required = all_cols[5]
                        description = all_cols[6]
                    elif len(all_cols) >= 4:
                        field_name = all_cols[0]
                        field_type = all_cols[1]
                        field_length = all_cols[2] if len(all_cols) > 2 else ""
                        is_required = all_cols[3] if len(all_cols) > 3 else ""
                        description = all_cols[4] if len(all_cols) > 4 else ""

                    if field_name:
                        api_spec["request_params"].append({
                            "level": level,
                            "name": field_name,
                            "type": field_type,
                            "length": field_length,
                            "required": is_required == "Y",
                            "description": description
                        })

        # 4. 提取响应字段
        response_table = None
        for card in soup.find_all('div', class_='layui-card'):
            header = card.find('div', class_='layui-card-header')
            if header and '响应数据' in header.get_text():
                response_table = card.find('table')
                break

        if response_table:
            rows = response_table.find_all('tr')[1:]  # 跳过表头
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 2:
                    all_cols = [td.get_text(strip=True) for td in cols]
                    if len(all_cols) >= 4:
                        field_name = all_cols[2]
                        description = all_cols[3]
                    else:
                        field_name = all_cols[0]
                        description = all_cols[1] if len(all_cols) > 1 else ""

                    if field_name:
                        api_spec["response_fields"].append({
                            "name": field_name,
                            "description": description
                        })

        # 5. 提取请求示例
        for pre in soup.find_all('pre', class_='layui-code'):
            title_attr = pre.get('lay-title', '')
            code_content = pre.get_text(strip=True)

            if '请求' in title_attr or (not api_spec["request_example"] and '{' in code_content):
                api_spec["request_example"] = code_content
            elif '响应' in title_attr or '返回' in title_attr:
                api_spec["response_example"] = code_content

    except Exception as e:
        print(f"Error parsing {api_name}: {e}")

    return api_spec


def main():
    """主函数：爬取所有 API 并生成 JSON"""
    output_dir = Path("docs/api_specs")
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"开始爬取 {len(API_NAMES)} 个 API 文档...")

    all_specs = {}

    for i, api_name in enumerate(API_NAMES, 1):
        print(f"[{i}/{len(API_NAMES)}] 正在处理 {api_name}...")

        # 获取 HTML
        html = fetch_html(api_name)
        if not html:
            print(f"  ✗ 获取失败")
            continue

        # 解析文档
        api_spec = parse_api_doc(html, api_name)

        # 保存单个 JSON
        output_file = output_dir / f"{api_name}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(api_spec, f, ensure_ascii=False, indent=2)

        all_specs[api_name] = api_spec
        print(f"  ✓ 已保存到 {output_file}")

    # 保存汇总 JSON
    summary_file = output_dir / "_all_apis.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(all_specs, f, ensure_ascii=False, indent=2)

    print(f"\n✓ 完成！共处理 {len(all_specs)} 个 API")
    print(f"✓ 汇总文件：{summary_file}")

    # 生成简要列表用于 Agent instruction
    summary_list = []
    for api_name, spec in all_specs.items():
        summary_list.append({
            "api_name": api_name,
            "display_name": spec["display_name"],
            "description": spec["description"]
        })

    summary_list_file = output_dir / "_api_summary_list.json"
    with open(summary_list_file, 'w', encoding='utf-8') as f:
        json.dump(summary_list, f, ensure_ascii=False, indent=2)

    print(f"✓ API 列表：{summary_list_file}")


if __name__ == "__main__":
    main()
