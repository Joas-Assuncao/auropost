from __future__ import annotations

from src.infra.gateways.jobs.base import FunctionInvokerPort, WorkerDispatcherPort

_dispatcher: WorkerDispatcherPort | None = None
_invoker: FunctionInvokerPort | None = None


def get_worker_dispatcher() -> WorkerDispatcherPort:
    global _dispatcher
    if _dispatcher is None:
        from src.infra.gateways.jobs.lambda_dispatcher import LambdaWorkerDispatcher

        _dispatcher = LambdaWorkerDispatcher()
    return _dispatcher


def get_function_invoker() -> FunctionInvokerPort:
    global _invoker
    if _invoker is None:
        from src.infra.gateways.jobs.lambda_dispatcher import LambdaFunctionInvoker

        _invoker = LambdaFunctionInvoker()
    return _invoker
