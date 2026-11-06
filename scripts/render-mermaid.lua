function CodeBlock(el)
  if not el.classes:includes("mermaid") then
    return nil
  end

  local image
  if el.text:match("IPAL%[") then
    image = "../../assets/diagrams/diagram-tata-letak.jpg"
  elseif el.text:match("Baca") then
    image = "../../assets/diagrams/diagram-siklus-kerja.jpg"
  elseif el.text:match("L0%{") then
    image = "../../assets/diagrams/diagram-proteksi-berlapis.jpg"
  elseif el.text:match("Simulator Python") then
    image = "../../assets/diagrams/diagram-arsitektur-perangkat-lunak.jpg"
  end

  if image then
    return pandoc.Para({pandoc.Image({}, image)})
  end

  return nil
end
