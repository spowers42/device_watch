from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Label, ListItem, ListView
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


class EventRecorder(FileSystemEventHandler):
    def __init__(self, app: DeviceWatcherApp) -> None:
        self.app = app

    def on_created(self, event) -> None:
        if event.is_directory:
            return
        self.app.log(f"Device created: {event.src_path}")
        self.app.call_from_thread(self.app.add_file, event.src_path)

    def on_deleted(self, event) -> None:
        if event.is_directory:
            return
        self.app.log(f"Device removed: {event.src_path}")
        self.app.call_from_thread(self.app.remove_file, event.src_path)


class DeviceWatcherApp(App):
    def __init__(self):
        super().__init__()
        self.observer = Observer()

    def compose(self) -> ComposeResult:
        yield Header()
        yield ListView(id="files")
        yield Footer()

    def on_mount(self) -> None:
        self.title = "Device Watcher"
        self.sub_title = "watching for changes in /dev/"

        event_handler = EventRecorder(self)
        self.observer.schedule(event_handler, path="/dev", recursive=False)
        self.observer.start()

    def add_file(self, file_path) -> None:
        files = self.query_one(ListView)
        files.append(ListItem(Label(str(file_path))))

    def remove_file(self, file_path) -> None:
        files = self.query_one(ListView)
        path = str(file_path)
        for i, child in enumerate(files.children):
            if isinstance(child, ListItem):
                label = child.query_one(Label)
                if label and label.content == path:
                    files.remove_items([i])
                    break

    def on_unmount(self) -> None:
        self.observer.stop()
        self.observer.join()
