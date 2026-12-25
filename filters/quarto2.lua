--- What Quarto 2 (as of 2.0.56) has no Markdown for or ignores, so that it and
--- Quarto 1 make the same pages from the same source.

local quarto2 = quarto.version >= '2'
local reading_page = quarto.doc.is_format('html') and not quarto.doc.is_format('revealjs')

-- Lists: it reads numbered ones only. A div asks for another style by Pandoc's
-- name for it:
--
--     ::: {list-style="LowerAlpha"}
--     1.  Predict the output.
--     :::
--
-- It has its own `.definition-list`, which this gives to Quarto 1.
function Div(div)
  if div.classes:includes('definition-list') then
    return pandoc.DefinitionList(div.content[1].content:map(function(item)
      return { item[1].content, item[2].content }
    end))
  end
  local style = div.attributes['list-style']
  if style then
    return div:walk { OrderedList = function(list)
      list.listAttributes = pandoc.ListAttributes(list.start, style, 'Period')
      return list
    end }.content
  end
end

-- `shift-heading-level-by`. An appendix stays at the level it has, or it would
-- belong to the section before it.
function Header(header)
  if not (quarto2 and reading_page) then return nil end
  if header.classes:includes('appendix') then
    header.classes:insert 'unlisted'
  else
    header.level = header.level + 1
  end
  return header
end

-- `pause: false`.
function Pandoc()
  if quarto2 and quarto.doc.is_format('revealjs') then
    quarto.doc.include_text('after-body', '<script>Reveal.configure({ pause: false });</script>')
  end
end
