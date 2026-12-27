"use client"

import { useState } from "react"
import { Logo } from "./Logo"
import { ArrR, IconSocial } from "./decor"
import { TileFaq } from "./HeroOrbit"

export function CtaBanner() {
  return (
    <section className="ap-section cta-banner" id="cta">
      <div className="ap-container">
        <div className="cta-card ap-rev">
          <div className="copy">
            <h2>
              Vamos <span className="italic" style={{ fontWeight: "600" }}>colaborar</span><br />
              com a sua <span className="underline">operação</span>!
            </h2>
          </div>
          <a href="mailto:operacao@auropost.com" className="btn">
            Falar com a operação <span className="arr"><ArrR color="var(--ink)" /></span>
          </a>
        </div>
      </div>
    </section>
  )
}

export function Faq() {
  const items = [
    { q: "O que é a AuroPost, exatamente?", a: "A AuroPost é uma agência de marketing operada por IA. Diferente de SaaS que oferecem IA para sua equipe usar, nós entregamos conteúdo finalizado — posts, e-mails e artigos prontos para publicar. Você contrata uma operação completa, não uma ferramenta." },
    { q: "Quais serviços a operação oferece?", a: "Pauta editorial, produção criativa (texto + visual), revisão editorial e entrega multicanal nos formatos nativos de IG, LinkedIn, X, e-mail e blog. Sempre com supervisão editorial humana antes da peça chegar até você." },
    { q: "Como funciona a cobrança?", a: "Cobrança por peça finalizada — sem mensalidade, sem assento, sem créditos. Você aprova a proposta, recebe a peça pronta, e o pagamento é feito após a entrega. Volume flexível mês a mês." },
    { q: "Como escolho o tipo de entrega ideal?", a: "A operação propõe um calendário editorial alinhado aos seus objetivos. Você revisa, aprova em bloco ou ajusta no detalhe. Nada é produzido sem briefing aprovado por você." },
    { q: "Qual é o processo padrão para começar?", a: "Você deixa o e-mail no formulário. Em até um dia útil, a operação retorna com uma proposta para a primeira peça — sem call de descoberta de 45 minutos, sem demo. Você aprova, a gente entrega." },
  ]
  const [open, setOpen] = useState(0)
  return (
    <section className="ap-section" id="faq">
      <div className="ap-container">
        <div className="sec-head ap-rev" style={{ fontSize: "46px" }}>
          <h2>Perguntas <span className="italic" style={{ fontWeight: "600" }}>frequentemente</span> respondidas</h2>
        </div>
        <div className="faq-grid">
          <div className="faq-list ap-rev">
            {items.map((it, i) => (
              <div key={i} className={`faq-item${open === i ? " is-open" : ""}`}>
                <button className="q" aria-expanded={open === i} onClick={() => setOpen(open === i ? -1 : i)}>
                  <span className="plus" aria-hidden="true">+</span>
                  <span>{it.q}</span>
                </button>
                <div className="a"><p style={{ margin: 0 }}>{it.a}</p></div>
              </div>
            ))}
          </div>
          <div className="faq-illo-wrap ap-rev" style={{ "--ap-delay": "120ms" } as React.CSSProperties}>
            <TileFaq />
          </div>
        </div>
      </div>
    </section>
  )
}

export function Footer() {
  const go = (id: string) => (e: React.MouseEvent) => {
    e.preventDefault()
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth" })
  }
  return (
    <footer className="ap-footer">
      <div className="ap-container">
        <a href="#top" className="foot-logo" onClick={(e) => { e.preventDefault(); window.scrollTo({ top: 0, behavior: "smooth" }) }} aria-label="auropost">
          <Logo height={36} color="#fff" />
        </a>
        <p className="foot-tagline" style={{ fontSize: "15px" }}>Sua ferramenta de IA para todo o ciclo editorial de sua presença digital.</p>
        <nav className="foot-nav">
          <a href="#operacao" onClick={go("operacao")}>Operação</a>
          <a href="#sobre" onClick={go("sobre")}>Sobre</a>
          <a href="#modelo" onClick={go("modelo")}>Modelo</a>
          <a href="#para-quem" onClick={go("para-quem")}>Para quem</a>
          <a href="#faq" onClick={go("faq")}>FAQ</a>
        </nav>
        <div className="foot-social">
          <a href="#" aria-label="Instagram"><IconSocial name="ig" size={16} /></a>
          <a href="#" aria-label="LinkedIn"><IconSocial name="li" size={16} /></a>
          <a href="#" aria-label="X"><IconSocial name="x" size={16} /></a>
          <a href="#" aria-label="YouTube"><IconSocial name="yt" size={16} /></a>
          <a href="#" aria-label="E-mail"><IconSocial name="mail" size={16} /></a>
        </div>
        <div className="foot-credit">© 2026 AUROPOST. TODOS OS DIREITOS RESERVADOS. · Desenvolvido por <a href="https://devjasj.com.br/">DEVJASJ</a></div>
      </div>
    </footer>
  )
}
