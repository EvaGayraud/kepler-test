from dishka import Container, make_container

from availability.setup.ioc.dishka_providers.domain_provider import DomainProvider
from availability.setup.ioc.dishka_providers.infrastructure.dsl_provider import DslProvider
from availability.setup.ioc.dishka_providers.infrastructure.persistence_provider import PersistenceProvider


class ContainerFactory:
    def create(self) -> Container:
        return make_container(DomainProvider(), PersistenceProvider(), DslProvider())
