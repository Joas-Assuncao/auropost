"""
Modelos SQLAlchemy legacy, relocados de backend/shared/db/models/ (mesma Base,
mesmas tabelas — apenas mudança de arquivo, ver refactor-052 fase 1).

`backend/shared/db/models/*.py` viram shims que re-exportam daqui, mantendo
todos os 80 imports legacy (`from shared.db.models.content import Content`)
funcionando sem alteração.

Nomeados como "legacy" porque `content`, `editorial`, `idea`, `billing` e
`social` ainda não têm contraparte na nova arquitetura (ao contrário de
`user`/`organization`, que já têm `user_model.py`/`organization_model.py`
próprios — ver a nota de duplicação em software-architecture.md §15.8). Um
domínio "graduará" desta pasta quando for migrado por completo (Fase 3-6).
"""

from src.infra.database.models.legacy.billing import (
    BillingCycle,
    Plan,
    Subscription,
    SubscriptionEvent,
    SubscriptionEventType,
    SubscriptionStatus,
    Usage,
)
from src.infra.database.models.legacy.content import (
    Content,
    ContentImage,
    ContentPublication,
    ContentStatus,
    ContentVersion,
    PublicationStatus,
)
from src.infra.database.models.legacy.editorial import (
    CommemorativeDate,
    EditorialItemApprovalStatus,
    EditorialPlan,
    EditorialPlanItem,
    EditorialPlanStatus,
)
from src.infra.database.models.legacy.external_post import (
    ExternalPost,
    ExternalPostCollectionStatus,
    ExternalPostMetricSnapshot,
)
from src.infra.database.models.legacy.idea import (
    Idea,
    IdeaPriority,
    IdeaReferenceFile,
    IdeaStatus,
)
from src.infra.database.models.legacy.organization import (
    DemoContent,
    DemoContentStatus,
    DemoContentType,
    OnboardingProfile,
    Organization,
    Persona,
    Workspace,
)
from src.infra.database.models.legacy.social import SocialAccount, SocialPlatform
from src.infra.database.models.legacy.user import (
    OrganizationRole,
    OrganizationUser,
    User,
)

__all__ = [
    # user
    "User",
    "OrganizationUser",
    "OrganizationRole",
    # organization
    "Organization",
    "Workspace",
    "OnboardingProfile",
    "Persona",
    "DemoContent",
    "DemoContentType",
    "DemoContentStatus",
    # billing
    "Plan",
    "Subscription",
    "SubscriptionEvent",
    "Usage",
    "BillingCycle",
    "SubscriptionStatus",
    "SubscriptionEventType",
    # social
    "SocialAccount",
    "SocialPlatform",
    # content
    "Content",
    "ContentVersion",
    "ContentImage",
    "ContentPublication",
    "ContentStatus",
    "PublicationStatus",
    # idea bank
    "Idea",
    "IdeaReferenceFile",
    "IdeaStatus",
    "IdeaPriority",
    # editorial
    "CommemorativeDate",
    "EditorialPlan",
    "EditorialPlanItem",
    "EditorialPlanStatus",
    "EditorialItemApprovalStatus",
    # external posts
    "ExternalPost",
    "ExternalPostMetricSnapshot",
    "ExternalPostCollectionStatus",
]
