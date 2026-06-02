import pytest
from textual.widgets import Label, ListItem

from devwatch.watcher import DeviceWatcherApp


@pytest.mark.asyncio
async def test_add_file_appends_list_item():
    app = DeviceWatcherApp()
    async with app.run_test() as pilot:
        files = app.query_one("#files")

        app.add_file("/dev/sda")
        await pilot.pause()

        assert len(files) == 1 # pyright: ignore[reportArgumentType]
        item = files.children[0]
        assert isinstance(item, ListItem)
        assert item.query_one(Label).content == "/dev/sda"


@pytest.mark.asyncio
async def test_add_file_multiple():
    app = DeviceWatcherApp()
    async with app.run_test() as pilot:
        files = app.query_one("#files")

        app.add_file("/dev/sda")
        app.add_file("/dev/sdb")
        app.add_file("/dev/sdc")
        await pilot.pause()

        assert len(files) == 3 # pyright: ignore[reportArgumentType]
        assert files.children[0].query_one(Label).content == "/dev/sda"
        assert files.children[1].query_one(Label).content == "/dev/sdb"
        assert files.children[2].query_one(Label).content == "/dev/sdc"


@pytest.mark.asyncio
async def test_remove_file_removes_matching_item():
    app = DeviceWatcherApp()
    async with app.run_test() as pilot:
        files = app.query_one("#files")

        app.add_file("/dev/sda")
        app.add_file("/dev/sdb")
        await pilot.pause()
        assert len(files) == 2 # pyright: ignore[reportArgumentType]

        app.remove_file("/dev/sda")
        await pilot.pause()

        assert len(files) == 1 # pyright: ignore[reportArgumentType]
        assert files.children[0].query_one(Label).content == "/dev/sdb"


@pytest.mark.asyncio
async def test_remove_file_only_removes_first_match():
    app = DeviceWatcherApp()
    async with app.run_test() as pilot:
        files = app.query_one("#files")

        app.add_file("/dev/sda")
        app.add_file("/dev/sdb")
        app.add_file("/dev/sda")
        await pilot.pause()
        assert len(files) == 3 # pyright: ignore[reportArgumentType]

        app.remove_file("/dev/sda")
        await pilot.pause()

        assert len(files) == 2 # pyright: ignore[reportArgumentType]
        assert files.children[0].query_one(Label).content == "/dev/sdb"
        assert files.children[1].query_one(Label).content == "/dev/sda"


@pytest.mark.asyncio
async def test_remove_nonexistent_file_does_nothing():
    app = DeviceWatcherApp()
    async with app.run_test() as pilot:
        files = app.query_one("#files")

        app.add_file("/dev/sda")
        await pilot.pause()
        assert len(files) == 1 # pyright: ignore[reportArgumentType]

        app.remove_file("/dev/nonexistent")
        await pilot.pause()

        assert len(files) == 1 # pyright: ignore[reportArgumentType]


@pytest.mark.asyncio
async def test_remove_file_empty_list_does_nothing():
    app = DeviceWatcherApp()
    async with app.run_test() as pilot:
        files = app.query_one("#files")
        assert len(files) == 0 # pyright: ignore[reportArgumentType]

        app.remove_file("/dev/sda")
        await pilot.pause()

        assert len(files) == 0 # pyright: ignore[reportArgumentType]
