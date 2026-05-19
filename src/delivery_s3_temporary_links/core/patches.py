import asyncio


_original_wait = asyncio.wait


async def _compatible_wait(fs, *args, **kwargs) -> tuple[set[asyncio.Task], set[asyncio.Task]]:
    """Оборачивает корутины в Task для совместимости с Python 3.11+"""

    fs = {asyncio.create_task(f) if asyncio.iscoroutine(f) else f for f in fs}
    return await _original_wait(fs, *args, **kwargs)


def apply_patches() -> None:
    """Применяет патч"""

    asyncio.wait = _compatible_wait  # type: ignore[assignment]
