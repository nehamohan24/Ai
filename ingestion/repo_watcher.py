"""
Watchdog-based file system watcher.
Triggers re-analysis when code/doc files change.
"""
import time
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent, FileCreatedEvent


class RepoChangeHandler(FileSystemEventHandler):
    WATCHED_EXTS = {".py", ".js", ".ts", ".md", ".txt", ".rst", ".pdf"}

    def __init__(self, on_change_callback):
        self.on_change = on_change_callback
        self._debounce_timer = None

    def _debounce(self, path):
        """Debounce rapid file saves — wait 2s before firing."""
        if self._debounce_timer:
            self._debounce_timer.cancel()
        self._debounce_timer = threading.Timer(2.0, self.on_change, args=[path])
        self._debounce_timer.start()

    def on_modified(self, event):
        if not event.is_directory and any(event.src_path.endswith(ext) for ext in self.WATCHED_EXTS):
            self._debounce(event.src_path)

    def on_created(self, event):
        if not event.is_directory and any(event.src_path.endswith(ext) for ext in self.WATCHED_EXTS):
            self._debounce(event.src_path)


class RepoWatcher:
    def __init__(self, repo_path: str, on_change_callback):
        self.repo_path = repo_path
        self.handler = RepoChangeHandler(on_change_callback)
        self.observer = Observer()

    def start(self):
        self.observer.schedule(self.handler, self.repo_path, recursive=True)
        self.observer.start()
        print(f"[RepoWatcher] Watching: {self.repo_path}")

    def stop(self):
        self.observer.stop()
        self.observer.join()