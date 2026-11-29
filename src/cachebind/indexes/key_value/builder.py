"""Build a registered key-value index from its parts and check that those parts agree."""

from collections.abc import Hashable
from typing import Any, cast

from cachebind.indexes._builder import (
    check_key,
    check_storage_type,
    check_value_type,
    generic_args,
    index_class,
    instance_class,
    serializer_class,
    serializer_types,
    storage_client_type,
)
from cachebind.indexes.key_value.async_index import AsyncKeyValueIndex
from cachebind.indexes.key_value.index import KeyValueIndex
from cachebind.serializers.serializer import Serializer
from cachebind.etc.breadcrumbs import Breadcrumbs, ColonBreadcrumbs, NoopBreadcrumbs
from cachebind.storage.key_value.async_storage import AsyncKeyValueStorage
from cachebind.storage.key_value.storage import KeyValueStorage


def build_key_value_index[
    ClientType,
    IdType: Hashable,
    ModelType,
    StorageType,
    Storage: KeyValueStorage[ClientType, str, StorageType],
](
    key: str,
    *,
    id_type: type[IdType],
    model_type: type[ModelType],
    serializer: Serializer[ModelType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> KeyValueIndex[ClientType, IdType, ModelType, StorageType]:
    """Register a sync key-value index whose id, model, serializer, and storage types agree.

    ``serializer`` and ``storage`` are instances. The returned index is registered
    and ready to use. Pass the storage client to each index method.
    """
    return cast(
        KeyValueIndex[ClientType, IdType, ModelType, StorageType],
        _build(
            key,
            id_type=id_type,
            model_type=model_type,
            serializer=serializer,
            storage=storage,
            breadcrumbs=breadcrumbs,
            base=KeyValueIndex,
            interface=KeyValueStorage,
            other=AsyncKeyValueStorage,
        ),
    )


def build_async_key_value_index[
    ClientType,
    IdType: Hashable,
    ModelType,
    StorageType,
    Storage: AsyncKeyValueStorage[ClientType, str, StorageType],
](
    key: str,
    *,
    id_type: type[IdType],
    model_type: type[ModelType],
    serializer: Serializer[ModelType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncKeyValueIndex[ClientType, IdType, ModelType, StorageType]:
    """Register an async key-value index whose id, model, serializer, and storage types agree.

    ``serializer`` and ``storage`` are instances. The returned index is registered
    and ready to use. Pass the storage client to each index method.
    """
    return cast(
        AsyncKeyValueIndex[ClientType, IdType, ModelType, StorageType],
        _build(
            key,
            id_type=id_type,
            model_type=model_type,
            serializer=serializer,
            storage=storage,
            breadcrumbs=breadcrumbs,
            base=AsyncKeyValueIndex,
            interface=AsyncKeyValueStorage,
            other=KeyValueStorage,
        ),
    )


def _build(
    key: str,
    *,
    id_type: Any,
    model_type: Any,
    serializer: Any,
    storage: Any,
    breadcrumbs: Breadcrumbs | None,
    base: type[KeyValueIndex[Any, Any, Any, Any]] | type[AsyncKeyValueIndex[Any, Any, Any, Any]],
    interface: type[KeyValueStorage[Any, Any, Any]] | type[AsyncKeyValueStorage[Any, Any, Any]],
    other: type[KeyValueStorage[Any, Any, Any]] | type[AsyncKeyValueStorage[Any, Any, Any]],
) -> Any:
    check_key(key)
    _check_id_type(key, id_type)
    instance_class(key, serializer, label="serializer")
    value_type, serializer_storage = serializer_types(key, serializer_class(serializer))
    check_value_type(key, model_type, value_type, label="model type")
    storage_cls = instance_class(key, storage, label="storage")
    storage_type = _storage_type(key, storage_cls, interface, other)
    check_storage_type(key, serializer_storage, storage_type, storage_cls)
    client_type = storage_client_type(key, storage_cls, interface)
    if breadcrumbs is None:
        breadcrumbs = ColonBreadcrumbs()
    else:
        instance_class(key, breadcrumbs, label="breadcrumbs")
    return index_class(
        key,
        serializer_instance=serializer,
        storage=storage,
        base=base,
        module=__name__,
        attributes={
            "identifier": id_type,
            "model": model_type,
            "client_type": client_type,
            "breadcrumbs": breadcrumbs,
        },
    )


def _check_id_type(key: str, id_type: Any) -> None:
    if isinstance(id_type, type) and id_type.__hash__ is not None:
        return
    raise TypeError(f"index {key!r}: id type must be a hashable class, got {id_type!r}")


def _storage_type(
    key: str,
    storage: type,
    interface: type,
    other: type,
) -> Any:
    args = generic_args(storage, interface)
    if args is None or len(args) != 3:
        if generic_args(storage, other) is not None:
            if interface is KeyValueStorage:
                raise TypeError(
                    f"index {key!r}: {storage.__name__} is asynchronous; "
                    "build_key_value_index requires KeyValueStorage"
                )
            raise TypeError(
                f"index {key!r}: {storage.__name__} is synchronous; "
                "build_async_key_value_index requires AsyncKeyValueStorage"
            )
        raise TypeError(
            f"index {key!r}: {storage.__name__} does not declare "
            f"{interface.__name__}[ClientType, FieldType, StorageType]"
        )
    field_type, storage_type = args[1:]
    if field_type is not str:
        raise TypeError(
            f"index {key!r}: {storage.__name__} field type must be str, got {field_type!r}"
        )
    return storage_type
