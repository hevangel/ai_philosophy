"""Step 1: copy on-series books into data/philosophy_on_series/{pdf,epub} with
corpus-standard numbered names (NNN - Title - Author.ext)."""
import shutil
import sys
from pathlib import Path

SRC = Path(sys.argv[1])
DST = Path(sys.argv[2])

# real books only; the four journal-review/summary files stay in scratchpad
BOOKS = [
    ("On_Anxiety_Salecl.pdf", "On Anxiety - Salecl"),
    ("On_Being_Authentic_Guignon.pdf", "On Being Authentic - Guignon"),
    ("On_Belief_Zizek.pdf", "On Belief - Zizek"),
    ("On_Cloning_Harris.pdf", "On Cloning - Harris"),
    ("On_Cosmopolitanism_and_Forgiveness_Derrida.pdf", "On Cosmopolitanism and Forgiveness - Derrida"),
    ("On_Courage_Scarre.pdf", "On Courage - Scarre"),
    ("On_Criticism_Carroll.pdf", "On Criticism - Carroll"),
    ("On_Delusion_Radden.pdf", "On Delusion - Radden"),
    ("On_Education_Brighouse.pdf", "On Education - Brighouse"),
    ("On_Evil_Morton.epub", "On Evil - Morton"),
    ("On_Film_Mulhall_2nd.pdf", "On Film - Mulhall 2nd edition"),
    ("On_Habit_Carlisle.pdf", "On Habit - Carlisle"),
    ("On_Humanism_Norman.pdf", "On Humanism - Norman"),
    ("On_Humour_Critchley.pdf", "On Humour - Critchley"),
    ("On_Immigration_and_Refugees_Dummett.pdf", "On Immigration and Refugees - Dummett"),
    ("On_Literature_Hillis_Miller.pdf", "On Literature - Hillis Miller"),
    ("On_Loyalty_Jollimore.pdf", "On Loyalty - Jollimore"),
    ("On_Manners_Stohr.pdf", "On Manners - Stohr"),
    ("On_Music_Gracyk.pdf", "On Music - Gracyk"),
    ("On_Personality_Goldie.pdf", "On Personality - Goldie"),
    ("On_Religion_Caputo.pdf", "On Religion - Caputo"),
    ("On_Science_Ridley.pdf", "On Science - Ridley"),
    ("On_Stories_Kearney.pdf", "On Stories - Kearney"),
    ("On_the_Human_Condition_Janicaud.pdf", "On the Human Condition - Janicaud"),
    ("On_the_Internet_Dreyfus.pdf", "On the Internet - Dreyfus"),
    ("On_the_Public_Hannay.pdf", "On the Public - Hannay"),
    ("On_Translation_Ricoeur.pdf", "On Translation - Ricoeur"),
    ("On_Waiting_Schweizer.pdf", "On Waiting - Schweizer"),
]

for i, (src_name, book_name) in enumerate(BOOKS, 1):
    f = SRC / src_name
    sub = f.suffix.lower().lstrip(".")  # pdf / epub
    out = DST / sub / f"{i:03d} - {book_name}{f.suffix}"
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, out)
    print(f"{i:03d}  {src_name}  ->  {out.relative_to(DST)}")
print("done")
