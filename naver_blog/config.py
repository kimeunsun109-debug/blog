from __future__ import annotations

import os
from dataclasses import dataclass


def _require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"환경 변수 {name}이(가) 필요합니다. Cursor Secrets 또는 .env에 설정하세요.")
    return value


@dataclass(frozen=True)
class Config:
    blog_id: str
    cdp_url: str
    new_name: str | None = None
    new_nick: str | None = None
    new_intro: str | None = None

    @classmethod
    def from_env(cls, *, require_blog_id: bool = True) -> Config:
        blog_id = os.environ.get("BLOG_ID", "").strip()
        if require_blog_id and not blog_id:
            raise RuntimeError(
                "BLOG_ID 환경 변수가 필요합니다. Cursor Secrets에 블로그 ID를 등록하세요."
            )

        return cls(
            blog_id=blog_id,
            cdp_url=os.environ.get("CDP_URL", "http://127.0.0.1:9222").strip(),
            new_name=os.environ.get("NEW_NAME") or None,
            new_nick=os.environ.get("NEW_NICK") or None,
            new_intro=os.environ.get("NEW_INTRO") or None,
        )

    def admin_url(self, redirect: str) -> str:
        return (
            f"https://admin.blog.naver.com/AdminMain.naver"
            f"?blogId={self.blog_id}&Redirect={redirect}"
        )

    @property
    def my_blog_url(self) -> str:
        return f"https://blog.naver.com/MyBlog.naver?blogId={self.blog_id}"

    @property
    def skin_list_url(self) -> str:
        return f"https://admin.blog.naver.com/{self.blog_id}/skin/list"

    @property
    def remocon_url(self) -> str:
        return (
            f"https://admin.blog.naver.com/Remocon.naver"
            f"?blogId={self.blog_id}&Redirect=Remocon"
        )
