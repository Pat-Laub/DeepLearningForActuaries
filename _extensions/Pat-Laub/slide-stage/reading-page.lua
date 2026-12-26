-- A slide that carries on from the one before has a blank title, the same title
-- again, or "(continued)". On the web page the text just carries on, so only the
-- title's id is kept, for links to it.
local last = {}

function Header(header)
  local title = pandoc.utils.stringify(header):gsub('%s*%([Cc]ont[^%s)]*%)$', '')
  if #header.content == 0 or header.level == last.level and title == last.title then
    return pandoc.Div({}, { id = header.identifier })
  end
  last = { level = header.level, title = title }
end
