from naver_blog.config import Config
from naver_blog.tasks import probe_basicinfo

if __name__ == "__main__":
    config = Config.from_env()
    raise SystemExit(probe_basicinfo(config))
