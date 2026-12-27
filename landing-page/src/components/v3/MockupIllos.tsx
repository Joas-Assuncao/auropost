"use client"

import { useState, useEffect, useRef, useCallback } from "react"
import { Sparkle, ScribbleArrow } from "./decor"

function useCountUp(target: number, { start = 0, duration = 1400, when = true } = {}) {
  const [val, setVal] = useState(start)
  useEffect(() => {
    if (!when) { setVal(target); return }
    const t0 = Date.now()
    let timer: ReturnType<typeof setTimeout>
    const tick = () => {
      const k = Math.min(1, (Date.now() - t0) / duration)
      const eased = 1 - Math.pow(1 - k, 3)
      setVal(Math.round(start + (target - start) * eased))
      if (k < 1) timer = setTimeout(tick, 32)
    }
    timer = setTimeout(tick, 32)
    const land = setTimeout(() => setVal(target), duration + 400)
    return () => { clearTimeout(timer); clearTimeout(land) }
  }, [target, when, start, duration])
  return val
}

function useInView(ref: React.RefObject<HTMLElement | null>, opts = { threshold: 0.15 }) {
  const [seen, setSeen] = useState(false)
  useEffect(() => {
    if (!ref.current || seen) return
    const r = ref.current.getBoundingClientRect()
    if (r.top < window.innerHeight && r.bottom > 0) { setSeen(true); return }
    const obs = new IntersectionObserver((es) => {
      es.forEach((e) => { if (e.isIntersecting) { setSeen(true); obs.disconnect() } })
    }, opts)
    obs.observe(ref.current)
    const safety = setTimeout(() => setSeen(true), 3000)
    return () => { obs.disconnect(); clearTimeout(safety) }
  }, [seen, ref, opts])
  return seen
}

function useInterval(cb: () => void, ms: number, when = true) {
  useEffect(() => {
    if (!when) return
    const id = setInterval(cb, ms)
    return () => clearInterval(id)
  }, [cb, ms, when])
}

function Typed({ phrases, speed = 36, hold = 1800 }: { phrases: string[]; speed?: number; hold?: number }) {
  const [i, setI] = useState(0)
  const [text, setText] = useState("")
  const [del, setDel] = useState(false)
  useEffect(() => {
    const cur = phrases[i % phrases.length]
    let t: ReturnType<typeof setTimeout>
    if (!del) {
      if (text.length < cur.length) t = setTimeout(() => setText(cur.slice(0, text.length + 1)), speed)
      else t = setTimeout(() => setDel(true), hold)
    } else {
      if (text.length > 0) t = setTimeout(() => setText(cur.slice(0, text.length - 1)), speed / 1.8)
      else { setDel(false); setI((x) => x + 1) }
    }
    return () => clearTimeout(t)
  }, [text, del, i, phrases, speed, hold])
  return <>{text}<span className="mc-caret" /></>
}

export function MockupSocial() {
  const ref = useRef<HTMLDivElement>(null)
  const inView = useInView(ref)
  const likes = useCountUp(2412, { when: inView, duration: 1500 })
  const comm = useCountUp(184, { when: inView, duration: 1200 })
  const SEC = 18
  const [s, setS] = useState(SEC)
  const tick = useCallback(() => setS((x) => (x <= 0 ? SEC : x - 1)), [])
  useInterval(tick, 1000, inView)

  const days = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
  const grid: ([string, string] | null)[][] = [
    [["ig", "ok"], ["li", "ok"]],
    [["ig", "rev"], null],
    [["x", "ok"], ["li", "draft"]],
    [["ig", "live"], null],
    [["li", "rev"], ["ig", "ok"]],
    [["ig", "ok"], null],
    [[null as unknown as string, ""], null],
  ]
  const stateClass: Record<string, string> = { ok: "is-ok", rev: "is-rev", draft: "is-draft", live: "is-live" }

  return (
    <div className="mock-card mc-social" ref={ref} style={{ backgroundColor: "rgb(255, 255, 255)", borderStyle: "solid", borderWidth: "1px" }}>
      <div className="mc-head">
        <span className="mc-mono">FEED · SEMANA 22</span>
        <span className="mc-pill mc-pill-soft"><span className="mc-num">12</span> posts agendados</span>
      </div>
      <div className="mc-week">
        {days.map((d, i) => (
          <div className="mc-week-col" key={i}>
            <div className="mc-week-label">{d}</div>
            <div className="mc-week-slots">
              {grid[i].map((slot, j) => {
                if (!slot || !slot[0]) return <div className="mc-week-slot is-empty" key={j} />
                const [ch, st] = slot
                return (
                  <div className={`mc-week-slot ${stateClass[st] || ""}`} key={j} style={{ backgroundColor: "rgb(221, 227, 254)" }}>
                    <span className="mc-week-ch" style={{ color: "rgb(0, 44, 243)" }}>{ch}</span>
                    {st === "live" && <span className="mc-week-live" />}
                  </div>
                )
              })}
            </div>
          </div>
        ))}
      </div>
      <div className="mc-post">
        <div className="mc-post-row">
          <div className="mc-post-thumb">
            <svg viewBox="0 0 60 60" width="60" height="60" aria-hidden="true">
              <defs>
                <pattern id="mc-stripes" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                  <line x1="0" y1="0" x2="0" y2="6" stroke="rgba(0,44,243,0.16)" strokeWidth="3" />
                </pattern>
              </defs>
              <rect width="60" height="60" fill="var(--brand-soft)" />
              <rect width="60" height="60" fill="url(#mc-stripes)" />
            </svg>
          </div>
          <div className="mc-post-info">
            <div className="mc-post-handle">@estudiolume</div>
            <div className="mc-post-cap">&ldquo;Quando a marca precisa <em>parar de operar a ferramenta</em>.&rdquo;</div>
          </div>
        </div>
        <div className="mc-post-foot">
          <span className="mc-post-met"><span className="mc-post-ic">♥</span>{likes.toLocaleString("pt-BR")}</span>
          <span className="mc-post-met"><span className="mc-post-ic">▢</span>{comm}</span>
          <span className="mc-post-met"><span className="mc-post-ic">↻</span>62</span>
          <span className="mc-post-spacer" />
          <span className="mc-post-time">há 4 min</span>
        </div>
      </div>
      <div className="mc-social-next">
        <div className="mc-mono mc-mono-tight">PRÓX. PUBLICAÇÃO</div>
        <div className="mc-social-cd">
          <span>00</span>
          <span className="mc-social-cd-sep">:</span>
          <span>{String(s).padStart(2, "0")}</span>
        </div>
        <div className="mc-social-cd-sub">post · LinkedIn</div>
      </div>
    </div>
  )
}

export function MockupEmail() {
  const ref = useRef<HTMLDivElement>(null)
  const inView = useInView(ref)
  const sent = useCountUp(12482, { when: inView, duration: 1700 })
  const total = 18420
  const open = useCountUp(64, { when: inView, duration: 1500 })
  const subjects = [
    "Quando parar de operar a ferramenta.",
    "O custo invisível de pagar por assento.",
    "Cadência sustentada não vem de software.",
  ]
  const events = [
    { name: "Maria · IG", t: "agora" },
    { name: "Bruno · Email", t: "1s atrás" },
    { name: "Camila · LinkedIn", t: "2s atrás" },
    { name: "Daniel · Web", t: "3s atrás" },
  ]
  const progress = Math.min(100, Math.round((sent / total) * 100))

  return (
    <div className="mock-card mc-email" ref={ref} style={{ backgroundColor: "rgb(255, 255, 255)", borderStyle: "solid", borderWidth: "1px" }}>
      <div className="mc-head">
        <span className="mc-mono">CAMPANHA E-1709 · NORTE+</span>
        <span className="mc-email-status"><span className="mc-email-dot" /> ENVIANDO</span>
      </div>
      <div className="mc-em-doc">
        <div className="mc-em-meta">
          <div><span className="mc-mono mc-mono-tight">DE</span><div>norte+ &lt;hi@norte.com&gt;</div></div>
          <div><span className="mc-mono mc-mono-tight">PARA</span><div>{total.toLocaleString("pt-BR")} assinantes</div></div>
        </div>
        <div className="mc-em-subject">
          <span className="mc-mono mc-mono-tight">ASSUNTO</span>
          <div className="mc-em-subject-t"><Typed phrases={subjects} /></div>
        </div>
        <div className="mc-em-body">
          <p>Caro time,</p>
          <p>Marketing virou software — e a conta voltou para o time de marca. <mark>Mas a entrega precisa voltar a ser pessoa.</mark> O que aconteceu é que assento e crédito viraram o produto.</p>
          <p className="mc-em-body-dim">A AuroPost foi desenhada para outro modelo. Você aprova…</p>
        </div>
      </div>
      <div className="mc-em-progress">
        <div className="mc-em-progress-head">
          <span><span className="mc-num">{sent.toLocaleString("pt-BR")}</span> / {total.toLocaleString("pt-BR")} enviados</span>
          <span className="mc-em-progress-pct">{progress}%</span>
        </div>
        <div className="mc-em-progress-track">
          <div className="mc-em-progress-fill" style={{ width: `${progress}%` }} />
        </div>
      </div>
      <div className="mc-em-float mc-em-open">
        <div className="mc-mono mc-mono-tight">ABERTURA</div>
        <div className="mc-em-open-pct">{open}<span className="mc-em-open-unit">%</span></div>
        <div className="mc-em-open-chips">
          <span className="mc-chip">Mobile</span>
          <span className="mc-chip">Desktop</span>
          <span className="mc-chip">Web</span>
        </div>
      </div>
      <div className="mc-em-float mc-em-feed">
        <div className="mc-feed-head" style={{ borderStyle: "solid", borderWidth: "0px" }}>
          <span className="mc-mono mc-mono-tight">ABERTURAS · AO VIVO</span>
          <span className="mc-feed-evt"><span className="mc-feed-evt-dot" /> AGORA</span>
        </div>
        <div className="mc-em-feed-rows">
          {events.map((e, i) => (
            <div className="mc-em-feed-row" key={i}>
              <span className="mc-em-feed-name">{e.name}</span>
              <span className="mc-em-feed-t">{e.t}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export function MockupContent() {
  const ref = useRef<HTMLDivElement>(null)
  const inView = useInView(ref)
  const readers = useCountUp(1847, { when: inView, duration: 1600 })
  const minutes = useCountUp(7, { when: inView, duration: 1300 })
  const score = useCountUp(92, { when: inView, duration: 1500 })
  const completion = useCountUp(78, { when: inView, duration: 1700 })

  return (
    <div className="mock-card mc-content" ref={ref} style={{ backgroundColor: "rgb(255, 255, 255)", borderWidth: "1px", borderStyle: "solid" }}>
      <div className="mc-head">
        <span className="mc-mono">ARTIGO A-0382 · GRÃO</span>
        <span className="mc-pill mc-pill-soft"><span className="mc-num">{readers.toLocaleString("pt-BR")}</span> leitores</span>
      </div>
      <div className="mc-art">
        <div className="mc-art-hero">
          <svg viewBox="0 0 200 80" preserveAspectRatio="none" aria-hidden="true">
            <defs>
              <pattern id="mc-art-stripes" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                <line x1="0" y1="0" x2="0" y2="8" stroke="rgba(0,44,243,0.18)" strokeWidth="4" />
              </pattern>
            </defs>
            <rect width="200" height="80" fill="var(--brand-soft)" />
            <rect width="200" height="80" fill="url(#mc-art-stripes)" />
          </svg>
          <span className="mc-art-hero-tag">imagem · capa</span>
        </div>
        <div className="mc-art-byline">
          <span>Por <em>Lia Sant&apos;Anna</em></span>
          <span className="mc-art-sep">·</span>
          <span>{minutes} min de leitura</span>
          <span className="mc-art-sep">·</span>
          <span>publicado há 2d</span>
        </div>
        <h4 className="mc-art-title">Por que sua marca precisa parar de operar a ferramenta</h4>
        <p className="mc-art-p">Quando entregar conteúdo virou pagar por assento, e cada peça começou a depender de um operador, a operação editorial passou a competir pelo tempo do próprio time de marca…</p>
        <p className="mc-art-p mc-art-p-dim">O caminho de volta passa por uma operação que entrega pronto — e essa é a tese deste ensaio.</p>
        <div className="mc-art-completion">
          <div className="mc-art-completion-track">
            <div className="mc-art-completion-fill" style={{ width: `${completion}%` }} />
          </div>
          <span className="mc-art-completion-l">{completion}% leem até o fim</span>
        </div>
      </div>
      <div className="mc-art-float mc-art-score">
        <div className="mc-art-score-head">
          <span className="mc-mono mc-mono-tight">SCORE EDITORIAL</span>
          <span className="mc-art-score-dot" />
        </div>
        <div className="mc-art-score-pct">{score}<span className="mc-art-score-unit">/100</span></div>
        <div className="mc-art-score-chips">
          <span className="mc-chip">Título</span>
          <span className="mc-chip">Meta</span>
          <span className="mc-chip">H2</span>
          <span className="mc-chip">Fontes</span>
        </div>
      </div>
      <div className="mc-art-float mc-art-derivs">
        <div className="mc-mono mc-mono-tight">DERIVADOS</div>
        <div className="mc-art-derivs-rows">
          <div className="mc-art-deriv-row"><span>Post · LinkedIn</span><span className="mc-art-deriv-st">pronto ✓</span></div>
          <div className="mc-art-deriv-row"><span>Carrossel · IG</span><span className="mc-art-deriv-st">pronto ✓</span></div>
          <div className="mc-art-deriv-row"><span>Newsletter · trecho</span><span className="mc-art-deriv-st mc-art-deriv-st-prog">em revisão</span></div>
        </div>
      </div>
    </div>
  )
}

export function Operacao() {
  return (
    <section className="ap-section operacao-detail" id="operacao-detalhe">
      <div className="ap-container">
        <div className="sec-head ap-rev">
          <h2 style={{ fontSize: "46px" }}>
            Fluxo criativo <span className="italic" style={{ fontWeight: "600" }}>como você</span> nunca viu.
          </h2>
          <p style={{ fontSize: "15px" }}>Três frentes, um fluxo só: Social Media, E-mail e Conteúdo. Você acompanha cada peça, do calendário ao impacto e só toca onde precisa.</p>
        </div>
        <div className="operacao-stack">
          <article className="operacao-cell ap-rev">
            <header className="operacao-cell-head">
              <span className="operacao-cell-tag">01 · Social Media</span>
              <h3>Calendário e feed que se sustentam sozinhos.</h3>
              <p>Posts para Instagram, LinkedIn e X — agendados, aprovados e publicados sem você precisar abrir a ferramenta. Você só revisa o que importa.</p>
              <small className="illo-note">Exemplo ilustrativo. Nomes e números fictícios.</small>
            </header>
            <div className="operacao-cell-illo">
              <MockupSocial />
              <Sparkle size={14} color="var(--brand)" style={{ position: "absolute", top: -10, right: 16, animation: "twinkle 2s ease-in-out infinite" }} />
            </div>
          </article>
          <article className="operacao-cell ap-rev is-flip" style={{ "--ap-delay": "100ms" } as React.CSSProperties}>
            <header className="operacao-cell-head">
              <span className="operacao-cell-tag">02 · Email Marketing</span>
              <h3>Newsletters que abrem e fluxos que convertem.</h3>
              <p>Da redação ao envio, da segmentação à abertura — tudo medido em tempo real. Você vê quem leu, quem clicou, e quando vale enviar a próxima.</p>
              <small className="illo-note">Exemplo ilustrativo. Nomes e números fictícios.</small>
            </header>
            <div className="operacao-cell-illo">
              <MockupEmail />
              <ScribbleArrow size={68} color="var(--ink)" style={{ position: "absolute", bottom: -16, right: -8 }} />
            </div>
          </article>
          <article className="operacao-cell ap-rev" style={{ "--ap-delay": "200ms" } as React.CSSProperties}>
            <header className="operacao-cell-head">
              <span className="operacao-cell-tag">03 · Content Marketing</span>
              <h3>Artigos longos que rendem derivados o mês inteiro.</h3>
              <p>Cada artigo nasce com plano de derivados — post, carrossel, newsletter, trecho de venda. Conteúdo editorial que volta multiplicado para o calendário.</p>
              <small className="illo-note">Exemplo ilustrativo. Nomes e números fictícios.</small>
            </header>
            <div className="operacao-cell-illo">
              <MockupContent />
            </div>
          </article>
        </div>
      </div>
    </section>
  )
}
