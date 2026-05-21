import asyncio
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


async def run_in_background(
    executor: ThreadPoolExecutor,
    func: Callable[P, R],
    /,
    *args: P.args,
    **kwargs: P.kwargs,
) -> R:
    loop = asyncio.get_running_loop()
    if kwargs:
        return await loop.run_in_executor(
            executor,
            partial(func, *args, **kwargs),
        )
    return await loop.run_in_executor(executor, func, *args)
