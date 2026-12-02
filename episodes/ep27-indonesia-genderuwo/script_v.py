# Ghosts of Asia - Episode 27: the Genderuwo (Indonesia, Central Java) - 2.1D survival version
# True facts used (read 2026-12-02):
#  - The genderuwo (also gendruwo) is a spirit of Javanese folklore, usually described as a large, hairy humanoid with
#    glowing red eyes (Mythlok "Genderuwo: The Trickster Spirit", 2024; popular-level source, so the video says "stories say").
#  - Anthropologist Clifford Geertz (The Religion of Java) counts the genderuwo among the "memedi": spirits that frighten
#    people but are "rather harmless"; it likes to play pranks, "such as throwing rocks at someone's roof at night"
#    (The Jakarta Post, 2018-11-01, "Four less popular, yet still scary Indonesian ghosts").
#  - Javanese belief says it likes certain places as its home, for example the big shady gayam tree, often by water
#    (detikJateng, 2022-11-10, "Pohon gayam dan mitos rumah genderuwo").
#  - It can mimic loved ones to lure people (Mythlok) - used as "some say".
#  - Mbah's rules (don't throw the stones back, don't answer a loved one's voice from the dark, ask what only they would
#    know) and the mosque drum (bedug) at dawn are story details, not sourced facts. Bima, Mbah, Sari, the sugar factory
#    and the village are fiction. Adult parts of the lore are left out on purpose.
PARTS = {
 "p1": [
  ("hook",    ["In Java, if pebbles fall around you at night... and no one is there...",
               "never throw them back."], 0.6, True),
  ("setup",   ["Central Java, three A.M. Bima's motorbike just died by the old Dutch sugar factory.",
               "Home is two kilometers away, through the factory yard.",
               "Phone: six percent. And Grandpa is texting."], 0.3, False),
  ("rule",    ["Something lives in the gayam tree by that factory, Mbah wrote.",
               "It throws stones to play. Never throw them back.",
               "And if someone you love calls from the dark... don't answer."], 0.3, False),
  ("yard",    ["Bima walked past the rusty rails and the giant chimney.",
               "Tok. A pebble fell behind him. Tok. Another, in front.",
               "And high in the gayam tree, two red eyes opened."], 0.4, True),
  ("mistake", ["Who's there? Bima threw a stone hard into the dark.",
               "Silence. Then, from inside the factory, his mother called: Bima... come here."], 0.5, True),
  ("cliff",   ["He hid in the old brick furnace and held his breath.",
               "Heavy footsteps. A huge hairy hand on the bricks.",
               "Then Ibu's voice, right outside: Bima, it's me. Answer... or stay silent?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Bima is hiding in the old furnace.",
               "And his mother's voice is right outside."], 0.3, False),
  ("voice",   ["Mbah's last text: Ask it something only she would know.",
               "Ibu... what's my little sister's name?",
               "Silence. Then a deep, slow laugh."], 0.6, True),
  ("run",     ["Bima crawled out the back and ran along the old cane rails.",
               "Stones rained down. Huge footsteps, closer... closer."], 0.4, True),
  ("gate",    ["At the village gate, Grandpa waited with a lantern. Don't look back!",
               "Behind Bima, Ibu called his name. Then his own voice.",
               "Then the mosque drum boomed for dawn... and the voices stopped."], 0.4, False),
  ("twist",   ["That night, at home: tok... on the roof.",
               "Then a small voice at the window: Mas Bima, let me in. It's Sari.",
               "But Sari was asleep... right next to him."], 0.9, True),
  ("explain", ["This is the Genderuwo of Javanese folklore: a huge, hairy spirit with red eyes.",
               "Stories say it lives in big shady trees, and throws stones at roofs at night, as a prank.",
               "Some say it can even copy the voice of someone you love."], 0.5, False),
  ("outro",   ["Would YOU have answered the voice?", "Indonesian friends, have stones ever fallen on YOUR roof at night?"], 0.6, False),
 ],
}
import os as _os
if _os.environ.get("ONLY"):
    PARTS = {_os.environ["ONLY"]: PARTS[_os.environ["ONLY"]]}
SAY = {"Bima": "Beema", "Mbah": "Mm-bah", "Ibu": "Ee-boo", "gayam": "gah-yahm", "Genderuwo": "Gen-deh-roo-woh",
       "Sari": "Sah-ree", "Mas ": "Mahss "}
