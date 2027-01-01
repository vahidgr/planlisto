# Landing page

One black page per language. The app's own screens, in that language, are the only pictures. Everything that moves follows the scroll position, in both directions.

| Scene | What happens while scrolling |
| --- | --- |
| Opening | Icon, headline and platforms. An iPad (an iPhone on narrow screens) lies flat below; it rises to face the reader |
| Statement | One paragraph lights up word by word |
| Status | The app's status circle fills: To Do (ring), In Progress (half, orange), Done (check, green) |
| On iPhone | One iPhone stays in place. Screens change as they do in the app: the task is pushed in from the side, Members and Deadline come up as sheets. The text beside it changes with them |
| In sync | iPad and iPhone glide in from both sides, in front of the Mac |
| Up to date | Three cards: changes, notification, invitation |
| Private | Three facts about data |
| Plans | Free and Team, side by side |
| End | Icon, App Store button or "coming soon", requirements, languages |

## Rules

- System font, the icon's blue, teal and orange, and the app's status colors. No other decoration.
- Headlines are one short sentence, from the App Store captions.
- Without JavaScript, or with Reduce Motion, or on a phone held sideways, nothing is pinned or hidden: the same content is a plain page, and each iPhone screen has its own phone.
- Widths from 320 points. Below 800, text is above the device.
- Arabic is mirrored, including the direction of movement.
- Frames are drawn in CSS. Apple's own product pictures are not used.
- No requests to other servers.

# Support and privacy

The same black page, bar, headline and language list as the landing page (`base.css`). People come here for an answer, so nothing is pinned.

| Part | Support | Privacy |
| --- | --- | --- |
| Opening | The icon's two cards with a question mark, title, address | The same cards with a lock, title, date |
| While scrolling | The cards drift apart | The lock closes; the summary lights up word by word; sections fade in |
| Content | One rounded list. Each question opens its answer; several can be open | A heading beside each text, above it below 800 |

- A link to one question (`support#subscribe`) opens it.
- Without JavaScript, or with Reduce Motion, all text can be read. Printing gives black text on white, with every answer.
