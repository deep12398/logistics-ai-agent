"""
API 规范加载器 - 从 JSON 文件加载 API 规范
"""

import json
from pathlib import Path
from typing import Dict, List, Optional


class APISpecLoader:
    """加载和管理 API 规范的类"""

    def __init__(self, specs_dir: str = "docs/api_specs"):
        """
        初始化 API 规范加载器

        Args:
            specs_dir: API 规范 JSON 文件所在目录
        """
        self.specs_dir = Path(specs_dir)
        self._specs_cache: Dict[str, dict] = {}
        self._load_all_specs()

    def _load_all_specs(self):
        """加载所有 API 规范到缓存"""
        if not self.specs_dir.exists():
            raise FileNotFoundError(f"API specs directory not found: {self.specs_dir}")

        for json_file in self.specs_dir.glob("*.json"):
            # 跳过汇总文件
            if json_file.name.startswith("_"):
                continue

            api_name = json_file.stem
            with open(json_file, 'r', encoding='utf-8') as f:
                self._specs_cache[api_name] = json.load(f)

        print(f"✓ Loaded {len(self._specs_cache)} API specifications")

    def get_spec(self, api_name: str) -> Optional[dict]:
        """
        获取指定 API 的规范

        Args:
            api_name: API 名称

        Returns:
            API 规范字典，如果不存在则返回 None
        """
        return self._specs_cache.get(api_name)

    def get_all_specs(self) -> Dict[str, dict]:
        """获取所有 API 规范"""
        return self._specs_cache

    def get_api_list(self) -> List[Dict[str, str]]:
        """
        获取所有 API 的简要列表（用于 Agent instruction）

        Returns:
            包含 api_name, display_name, description 的列表
        """
        api_list = []
        for api_name, spec in self._specs_cache.items():
            api_list.append({
                "api_name": api_name,
                "display_name": spec.get("display_name", api_name),
                "description": spec.get("description", "")
            })
        return sorted(api_list, key=lambda x: x["api_name"])

    def generate_tool_docstring(self, api_name: str) -> str:
        """
        根据 API 规范生成工具函数的 docstring

        Args:
            api_name: API 名称

        Returns:
            格式化的 docstring 字符串
        """
        spec = self.get_spec(api_name)
        if not spec:
            return f"API {api_name} not found"

        docstring_parts = [
            spec.get("display_name", api_name),
            "",
            "接口说明：",
            spec.get("description", ""),
        ]

        # 添加重要提示
        important_notes = spec.get("important_notes", [])
        if important_notes:
            docstring_parts.append("")
            docstring_parts.append("重要提示：")
            for note in important_notes:
                docstring_parts.append(f"- {note}")

        # 添加端点信息
        endpoints = spec.get("endpoints", [])
        if endpoints:
            docstring_parts.append("")
            docstring_parts.append("API 端点：")
            for endpoint in endpoints:
                url = endpoint.get("url", "")
                desc = endpoint.get("description", "")
                note = endpoint.get("note", "")
                docstring_parts.append(f"- {desc}: {url}")
                if note:
                    docstring_parts.append(f"  {note}")

        # 添加请求方式
        method = spec.get("method", "")
        if method:
            docstring_parts.append("")
            docstring_parts.append(f"请求方式：{method}")

        # 添加认证信息
        docstring_parts.append("")
        docstring_parts.append("认证：需要 authorization 对象（code + token）")

        return "\n".join(docstring_parts)

    def get_request_example(self, api_name: str) -> Optional[str]:
        """获取 API 的请求示例"""
        spec = self.get_spec(api_name)
        if spec:
            return spec.get("request_example", "")
        return None

    def get_response_example(self, api_name: str) -> Optional[str]:
        """获取 API 的响应示例"""
        spec = self.get_spec(api_name)
        if spec:
            return spec.get("response_example", "")
        return None


# 全局实例
_loader_instance: Optional[APISpecLoader] = None


def get_api_loader() -> APISpecLoader:
    """获取 APISpecLoader 的全局实例（单例模式）"""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = APISpecLoader()
    return _loader_instance
