"""High-level email sending functions.

All functions route through get_email_provider() so the underlying transport
(Resend, SES, etc.) is swapped via EMAIL_PROVIDER env var without touching
call sites.
"""
from __future__ import annotations

from src.infra.gateways.email.factory import get_email_provider


def _send(to: str, subject: str, html_body: str) -> None:
    get_email_provider().send(to, subject, html_body)


def send_approval_requested(
    to_email: str,
    approver_name: str,
    content_title: str,
    schedule_url: str,
) -> None:
    subject = f"[Auropost] Você foi designado como aprovador: {content_title}"
    body = f"""
    <p>Olá, {approver_name}!</p>
    <p>Você foi designado como aprovador para o conteúdo <strong>{content_title}</strong>.</p>
    <p><a href="{schedule_url}">Clique aqui para revisar e aprovar</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_approval_reminder(
    to_email: str,
    approver_name: str,
    content_title: str,
    schedule_url: str,
    kind: str,
) -> None:
    hours = kind.replace("h", "")
    subject = f"[Auropost] Lembrete: aprovação pendente há {hours}h — {content_title}"
    body = f"""
    <p>Olá, {approver_name}!</p>
    <p>O conteúdo <strong>{content_title}</strong> ainda está aguardando sua aprovação há {hours} hora(s).</p>
    <p><a href="{schedule_url}">Clique aqui para revisar e aprovar</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_approval_decided(
    to_email: str,
    requester_name: str,
    content_title: str,
    decision: str,
    schedule_url: str,
) -> None:
    verb = "aprovado" if decision == "approved" else "rejeitado"
    subject = f"[Auropost] Conteúdo {verb}: {content_title}"
    body = f"""
    <p>Olá, {requester_name}!</p>
    <p>O conteúdo <strong>{content_title}</strong> foi <strong>{verb}</strong>.</p>
    <p><a href="{schedule_url}">Ver detalhes</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_external_link(
    to_email: str,
    client_name: str,
    content_title: str,
    portal_url: str,
    expires_days: int,
) -> None:
    subject = f"[Auropost] Conteúdo aguardando sua aprovação: {content_title}"
    body = f"""
    <p>Olá, {client_name or 'cliente'}!</p>
    <p>O conteúdo <strong>{content_title}</strong> está aguardando sua aprovação.</p>
    <p>Este link é válido por {expires_days} dia(s) e pode ser usado apenas uma vez.</p>
    <p><a href="{portal_url}">Revisar e aprovar</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_organization_invite(
    to_email: str,
    org_name: str,
    invite_url: str,
    expires_days: int,
) -> None:
    subject = f"[Auropost] Você foi convidado para a organização {org_name}"
    body = f"""
    <p>Olá!</p>
    <p>Você foi convidado para fazer parte da organização <strong>{org_name}</strong> no Auropost.</p>
    <p>Este convite é válido por {expires_days} dia(s).</p>
    <p><a href="{invite_url}">Aceitar convite</a></p>
    <p>Se você não esperava este e-mail, pode ignorá-lo com segurança.</p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_external_decision_to_manager(
    to_email: str,
    manager_name: str,
    client_name: str,
    client_email: str,
    content_title: str,
    decision: str,
    note: str | None,
    schedule_url: str,
) -> None:
    verb = "aprovou" if decision == "approved" else "rejeitou"
    note_html = f"<p><em>Nota: {note}</em></p>" if note else ""
    subject = f"[Auropost] Cliente {verb} o conteúdo: {content_title}"
    body = f"""
    <p>Olá, {manager_name}!</p>
    <p>{client_name or client_email} {verb} o conteúdo <strong>{content_title}</strong>.</p>
    {note_html}
    <p><a href="{schedule_url}">Ver detalhes</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_publication_failed(
    to_email: str,
    workspace_name: str,
    content_title: str,
    platform: str,
    schedule_url: str,
    reason: str,
) -> None:
    subject = f"[Auropost] Falha ao publicar: {content_title}"
    body = f"""
    <p>Olá!</p>
    <p>A publicação de <strong>{content_title}</strong> no <strong>{platform}</strong>
    ({workspace_name}) <strong>não foi concluída</strong>.</p>
    <p>Motivo: {reason}</p>
    <p><a href="{schedule_url}">Revisar e republicar</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_plan_ready(
    to_email: str,
    workspace_name: str,
    plan_url: str,
    is_trial: bool = False,
    planned_count: int = 0,
) -> None:
    intro = (
        f"Seu planejamento editorial dos próximos 14 dias para <strong>{workspace_name}</strong> está "
        f"pronto, usando os {planned_count} conteúdos do seu trial."
        if is_trial
        else f"Seu planejamento editorial dos próximos 30 dias para <strong>{workspace_name}</strong> está pronto."
    )
    subject = f"[Auropost] Seu planejamento editorial está pronto — {workspace_name}"
    body = f"""
    <p>Olá!</p>
    <p>{intro}</p>
    <p><a href="{plan_url}" style="
        display:inline-block;padding:12px 24px;background:#6366f1;color:#fff;
        border-radius:8px;text-decoration:none;font-weight:600;">
        Ver planejamento
    </a></p>
    <p style="margin-top:24px;"><strong>Como funciona o planejamento editorial:</strong></p>
    <ol>
        <li>Revise o conceito, a legenda e o briefing de cada post planejado.</li>
        <li>Aprove um post e a imagem é gerada automaticamente, com o post agendado para a data planejada
        (consome 1 crédito do seu limite).</li>
        <li>Não gostou de alguma parte? Peça ajustes quantas vezes precisar antes de aprovar.</li>
        <li>Posts que você não aprovar não consomem créditos.</li>
    </ol>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_connect_social_reminder(
    to_email: str,
    workspace_name: str,
    integrations_url: str,
) -> None:
    subject = f"[Auropost] Conecte sua rede social para começar — {workspace_name}"
    body = f"""
    <p>Olá!</p>
    <p>Falta pouco para <strong>{workspace_name}</strong> começar a publicar! Conecte uma conta do
    Instagram ou LinkedIn para gerarmos automaticamente o seu planejamento editorial.</p>
    <p><a href="{integrations_url}" style="
        display:inline-block;padding:12px 24px;background:#6366f1;color:#fff;
        border-radius:8px;text-decoration:none;font-weight:600;">
        Conectar rede social
    </a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_queue_empty(
    to_email: str,
    workspace_name: str,
    workspace_url: str,
    days_remaining: int,
) -> None:
    subject = f"[Auropost] Sua fila de conteúdo está acabando — {workspace_name}"
    body = f"""
    <p>Olá!</p>
    <p><strong>{workspace_name}</strong> tem apenas {days_remaining} dia(s) de conteúdo planejado
    restantes.</p>
    <p>Acesse o planejamento para revisar ou aguarde a geração automática do próximo ciclo.</p>
    <p><a href="{workspace_url}">Ver planejamento</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)


def send_reconnect_required(
    to_email: str,
    workspace_name: str,
    platform_label: str,
    connect_url: str,
) -> None:
    subject = f"[Auropost] Reconecte sua conta {platform_label} — {workspace_name}"
    body = f"""
    <p>Olá!</p>
    <p>A conexão de <strong>{platform_label}</strong> em <strong>{workspace_name}</strong> precisa
    ser renovada para continuarmos publicando e medindo os resultados dos seus posts.</p>
    <p><a href="{connect_url}">Reconectar agora</a></p>
    <p>— Equipe Auropost</p>
    """
    _send(to_email, subject, body)
