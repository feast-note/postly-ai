"""날짜별 로그 파일 관리 — app/logs/YYYY-MM-DD/api.log 에 기록합니다."""

import logging
import os
from datetime import datetime
from pathlib import Path


class AppLogger:
    """애플리케이션 로거 — 날짜별 폴더에 api.log를 기록합니다.

    사용법:
        from app.core.log import logger
        logger.info("서버 시작")
        logger.error("에러 발생", exc_info=True)
    """

    _instance: "AppLogger | None" = None
    _logger: logging.Logger | None = None

    def __new__(cls) -> "AppLogger":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_logger()
        return cls._instance

    def _get_log_dir(self) -> Path:
        """오늘 날짜 기반 로그 디렉토리를 반환합니다."""
        today = datetime.now().strftime("%Y-%m-%d")
        log_dir = Path(__file__).resolve().parent.parent / "logs" / today
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir

    def _init_logger(self) -> None:
        """로거를 초기화합니다."""
        self._logger = logging.getLogger("postly-ai")
        self._logger.setLevel(logging.DEBUG)

        # 중복 핸들러 방지
        if self._logger.handlers:
            return

        # 포맷 설정
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # 파일 핸들러 (날짜별 폴더)
        log_file = self._get_log_dir() / "api.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)

        # 콘솔 핸들러
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)

    def _refresh_file_handler(self) -> None:
        """날짜가 바뀌면 파일 핸들러를 갱신합니다."""
        if not self._logger:
            return
        log_file = self._get_log_dir() / "api.log"
        for handler in self._logger.handlers:
            if isinstance(handler, logging.FileHandler):
                if Path(handler.baseFilename) != log_file:
                    self._logger.removeHandler(handler)
                    handler.close()
                    formatter = handler.formatter
                    new_handler = logging.FileHandler(log_file, encoding="utf-8")
                    new_handler.setLevel(logging.DEBUG)
                    new_handler.setFormatter(formatter)
                    self._logger.addHandler(new_handler)
                break

    def debug(self, msg: str, **kwargs) -> None:
        self._refresh_file_handler()
        self._logger.debug(msg, **kwargs)

    def info(self, msg: str, **kwargs) -> None:
        self._refresh_file_handler()
        self._logger.info(msg, **kwargs)

    def warning(self, msg: str, **kwargs) -> None:
        self._refresh_file_handler()
        self._logger.warning(msg, **kwargs)

    def error(self, msg: str, **kwargs) -> None:
        self._refresh_file_handler()
        self._logger.error(msg, **kwargs)

    def critical(self, msg: str, **kwargs) -> None:
        self._refresh_file_handler()
        self._logger.critical(msg, **kwargs)


# 싱글턴 인스턴스 — 어디서든 import해서 사용
logger = AppLogger()
