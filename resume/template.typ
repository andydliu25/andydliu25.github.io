// Layout only. Edit resume.typ to change the content.
#let resume(body) = {
  set page(paper: "us-letter", margin: (top: 35pt, bottom: 35pt, x: 39.5pt))
  set document(title: "Andy D Liu Electrical Engineering Resume", author: "Andy D Liu")
  set text(font: "Liberation Serif", size: 9pt, lang: "en")
  set par(leading: 4.6pt, spacing: 0pt, justify: false)
  set block(spacing: 0pt)
  body
}

#let header(name, contact) = {
  align(center, text(size: 16pt, weight: "bold", name))
  v(7pt)
  align(center, text(size: 8.5pt, contact))
  v(9.5pt)
}

#let section(name, first: false) = {
  if not first { v(20pt) }
  block(below: 5.3pt)[
    #text(size: 10pt, weight: "bold", name)
    #v(2.5pt)
    #line(length: 100%, stroke: 0.4pt + rgb("#888888"))
  ]
}

#let row(left, right: []) = {
  block(below: 4.6pt)[#left #h(1fr) #right]
}

#let bullet(body) = {
  block(above: 5.5pt, below: 6pt, breakable: false)[
    #grid(
      columns: (13pt, 1fr),
      [#h(3.5pt)•],
      body,
    )
  ]
}

#let entry-gap() = v(8pt)
