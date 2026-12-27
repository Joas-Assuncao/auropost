"use client"

import { useState, Fragment } from "react"
import { ArrR } from "./decor"

export function Quote() {
  return (
    <section className="ap-section quote-block">
      <div className="ap-container">
        <div className="quote-card ap-rev">
          <span className="qmark">&ldquo;</span>
          <blockquote>Marketing virou software. <em style={{ fontWeight: 600 }}>A gente trouxe ele de volta a ser uma operação</em> — com gente que se importa, e sistemas que sustentam o ritmo.</blockquote>
          <div className="sig">
            <span className="nm">Equipe Editorial · AuroPost</span>
          </div>
        </div>
      </div>
    </section>
  )
}

export function WhyChoose() {
  const cards = [
    { o: "01", t: "Sem mensalidade", b: "Cobrança por peça finalizada. Você decide o volume mês a mês. Sem cartão para começar." },
    { o: "02", t: "Conteúdo finalizado", b: "Nada de prompts, créditos, dashboards. Você recebe pronto para publicar, no formato nativo." },
    { o: "03", t: "Cadência sustentada", b: "Calendário propositivo a cada ciclo — pauta que aprende com a performance do anterior." },
    { o: "04", t: "Marca + operação", b: "Sua identidade preservada. Logo, paleta, voz — versionados e respeitados em toda entrega." },
  ]
  return (
    <section className="why" id="por-que">
      <div className="ap-container">
        <div className="why-grid">
          <div className="why-head ap-rev">
            <h2 style={{ fontSize: "45px" }}>Por que escolher uma <span className="italic" style={{ fontWeight: "600" }}>operação</span></h2>
          </div>
          <div className="why-cards">
            {cards.map((c, i) => (
              <article key={i} className="sticky-card ap-rev" style={{ "--ap-delay": `${i * 80}ms` } as React.CSSProperties}>
                <span className="ord">{c.o}</span>
                <h4>{c.t}</h4>
                <p>{c.b}</p>
              </article>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}

const PRICING_DATA = [
  {
    id: "social",
    label: "Social Media",
    tagline: "Posts e carrosséis recorrentes para Instagram, LinkedIn e X.",
    unit: "semana",
    pieceSing: "post",
    piecePlur: "posts",
    features: ["Pauta editorial propositiva", "Produção de texto + visual", "Revisão editorial humana", "Publicação no formato nativo do canal"],
    tiers: [
      { key: "basico", name: "Básico", n: 3 },
      { key: "padrao", name: "Padrão", n: 5 },
      { key: "avancado", name: "Avançado", n: 7 },
    ],
  },
  {
    id: "email",
    label: "Email Marketing",
    tagline: "Newsletters editoriais e fluxos de nutrição que não cansam a base.",
    unit: "mês",
    pieceSing: "e-mail",
    piecePlur: "e-mails",
    features: ["Pauta editorial propositiva", "Produção de texto + visual", "Revisão editorial humana", "Publicação no formato nativo do canal"],
    tiers: [
      { key: "basico", name: "Básico", n: 1 },
      { key: "padrao", name: "Padrão", n: 2 },
      { key: "avancado", name: "Avançado", n: 4 },
    ],
  },
  {
    id: "content",
    label: "Marketing de Conteúdo",
    tagline: "Artigos longos editoriais — com plano de derivados já embutido.",
    unit: "mês",
    pieceSing: "artigo",
    piecePlur: "artigos",
    features: ["Pauta editorial propositiva", "Produção de texto + visual", "Revisão editorial humana", "Publicação no formato nativo do canal"],
    tiers: [
      { key: "basico", name: "Básico", n: 1 },
      { key: "padrao", name: "Padrão", n: 2 },
      { key: "avancado", name: "Avançado", n: 4 },
    ],
  },
]

type SelState = Record<string, string | null>

export function Pricing() {
  const [sel, setSel] = useState<SelState>({ social: "padrao", email: "basico", content: "padrao" })
  const pick = (id: string, key: string) => setSel((s) => ({ ...s, [id]: s[id] === key ? null : key }))

  const selectedItems = PRICING_DATA.map((svc) => {
    const tier = svc.tiers.find((t) => t.key === sel[svc.id])
    return tier ? { svc, tier } : null
  }).filter(Boolean) as { svc: typeof PRICING_DATA[number]; tier: { key: string; name: string; n: number } }[]

  return (
    <section className="ap-section pricing-modular" id="modelo">
      <div className="ap-container">
        <div className="sec-head ap-rev">
          <h2 style={{ fontSize: "45px" }}>Monte seu plano. <span className="italic" style={{ fontWeight: "600" }}>Pague só o necessário.</span></h2>
          <p style={{ fontSize: "15px" }}>Três serviços, três níveis. Você contrata cada um separadamente. Sem mensalidade, sem assento, sem crédito: cobrança apenas pelo necessário.</p>
        </div>
        <div className="pricing-mod-grid">
          {PRICING_DATA.map((svc, si) => {
            const active = sel[svc.id]
            return (
              <article key={svc.id} className={`pm-card ap-rev${active ? " is-active" : ""}`} style={{ "--ap-delay": `${si * 100}ms` } as React.CSSProperties}>
                <header className="pm-card-head">
                  <h4 style={{ color: "rgb(0, 44, 243)" }}>{svc.label}</h4>
                  <p>{svc.tagline}</p>
                </header>
                <div className="pm-tiers" role="radiogroup" aria-label={`Plano de ${svc.label}`}>
                  {svc.tiers.map((t) => (
                    <button key={t.key} type="button" role="radio" aria-checked={active === t.key} className={`pm-tier${active === t.key ? " is-selected" : ""}`} onClick={() => pick(svc.id, t.key)}>
                      <span className="pm-tier-name">{t.name}</span>
                      <span className="pm-tier-n">{t.n}<span className="pm-tier-unit"> {t.n === 1 ? svc.pieceSing : svc.piecePlur} / {svc.unit}</span></span>
                    </button>
                  ))}
                </div>
                {active && (
                  <div className="pm-card-foot">
                    <button className="pm-clear" onClick={() => pick(svc.id, active)} aria-label="Remover">remover</button>
                  </div>
                )}
              </article>
            )
          })}
        </div>
        <div id="cta" className={`pm-summary ap-rev${selectedItems.length ? " is-on" : ""}`}>
          <div className="pm-summary-left">
            <span className="label-mono">— Seu pacote</span>
            {selectedItems.length === 0 ? (
              <h3>Nenhum serviço selecionado.<br /><span className="italic">Escolha um nível acima.</span></h3>
            ) : (
              <h3>
                {selectedItems.map((it, i) => (
                  <Fragment key={it.svc.id}>
                    <span className="pm-summary-bit">
                      <b>{it.tier.n}</b> {it.tier.n === 1 ? it.svc.pieceSing : it.svc.piecePlur}
                      <span className="pm-summary-unit"> / {it.svc.unit}</span>
                    </span>
                    {i < selectedItems.length - 1 && <span className="pm-summary-plus">+</span>}
                  </Fragment>
                ))}
              </h3>
            )}
            {selectedItems.length > 0 && (
              <div className="pm-summary-features">
                <span className="mc-mono mc-mono-tight">EM TODOS OS PLANOS</span>
                <ul>
                  {selectedItems[0].svc.features.map((f, i) => (
                    <li key={i}>
                      <span className="pm-check">
                        <svg width="9" height="9" viewBox="0 0 8 8" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M1 4 L3 6 L7 1.6" /></svg>
                      </span>
                      {f}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <p></p>
          </div>
          <div className="pm-summary-right" style={{ gap: "12px" }}>
            <a href="https://app.auropost.com/register" className="btn btn-brand">
              {selectedItems.length === 0 ? "Falar com a equipe" : "Contratar Plano"} <span className="arr"><ArrR /></span>
            </a>
            <span className="pm-summary-fine">CANCELE A QUALQUER MOMENTO</span>
          </div>
        </div>
      </div>
    </section>
  )
}

export function Audience() {
  return (
    <section className="ap-section" id="para-quem">
      <div className="ap-container">
        <div className="sec-head ap-rev">
          <h2 style={{ fontSize: "46px" }}>Dois perfis. <span className="italic" style={{ fontWeight: "600" }}>Mesmo fluxo.</span></h2>
          <p style={{ fontSize: "15px" }}>A Auropost foi desenhada para marcas que precisam de ritmo editorial sustentado e para agências que precisam de capacidade sob demanda.</p>
        </div>
        <div className="aud-grid">
          <div className="aud-card ap-rev">
            <div className="ic-circle">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                <path d="M3 12 L21 4 L17 22 L13 13 L4 11 Z" />
              </svg>
            </div>
            <span className="label-mono">Marcas</span>
            <h4 style={{ fontSize: "25px" }}>Para times de marketing que querem <span className="italic" style={{ fontWeight: "600", fontSize: "25px" }}>parar de operar a ferramenta</span>.</h4>
            <p>Se seu time hoje passa metade do dia editando prompts e batalhando com créditos, você está pagando duas vezes. Aqui o time só aprova.</p>
            <ul>
              <li><span className="ord">01</span><span>Operação editorial completa, sem ampliar o headcount.</span></li>
              <li><span className="ord">02</span><span>Cadência por canal definida em até uma semana de onboarding.</span></li>
              <li><span className="ord">03</span><span>Sua marca não fica refém de operador de ferramenta — sai pronto.</span></li>
              <li><span className="ord">04</span><span>Cobrança por peça aprovada. Volume flexível mês a mês.</span></li>
            </ul>
          </div>
          <div className="aud-card ap-rev" style={{ "--ap-delay": "100ms" } as React.CSSProperties}>
            <div className="ic-circle">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="9" cy="12" r="6" />
                <circle cx="16" cy="14" r="6" />
              </svg>
            </div>
            <span className="label-mono">Agências</span>
            <h4 style={{ fontSize: "26px" }}>Para agências que precisam de <span className="italic" style={{ fontWeight: "600", fontSize: "25px" }}>capacidade sob demanda</span>.</h4>
            <p>White-label opcional. Sua entrega, seu cliente, sua relação. A AuroPost entra como capacidade — você mantém o relacionamento e a margem.</p>
            <ul>
              <li><span className="ord">01</span><span>Subcontratação por peça, com SLA editorial documentado.</span></li>
              <li><span className="ord">02</span><span>White-label disponível — entregas saem com a sua marca.</span></li>
              <li><span className="ord">03</span><span>Capacidade adicional sem ampliar o time fixo.</span></li>
              <li><span className="ord">04</span><span>NDA e cláusulas de confidencialidade no contrato padrão.</span></li>
            </ul>
          </div>
        </div>
      </div>
    </section>
  )
}
