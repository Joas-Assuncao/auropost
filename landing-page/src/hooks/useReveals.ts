"use client"

import { useEffect } from "react"

export function useReveals() {
  useEffect(() => {
    const apply = () => {
      const els = document.querySelectorAll<HTMLElement>(".ap-rev:not(.is-in)")
      const obs = new IntersectionObserver(
        (entries) => {
          entries.forEach((e) => {
            if (e.isIntersecting) {
              e.target.classList.add("is-in")
              obs.unobserve(e.target)
            }
          })
        },
        { threshold: 0, rootMargin: "0px 0px -10% 0px" }
      )
      els.forEach((el) => {
        const r = el.getBoundingClientRect()
        if (r.top < window.innerHeight && r.bottom > 0) el.classList.add("is-in")
        else obs.observe(el)
      })
      return obs
    }
    const obs = apply()
    const safety = setTimeout(() => {
      document.querySelectorAll<HTMLElement>(".ap-rev:not(.is-in)").forEach((el) => el.classList.add("is-in"))
    }, 3000)
    return () => {
      obs.disconnect()
      clearTimeout(safety)
    }
  }, [])
}
