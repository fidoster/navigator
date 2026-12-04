"""Interface languages: English (source) and Finnish.

English text is the key. FI maps it to Finnish for the server-rendered pages,
and FI_JS holds the strings the browser scripts need. A missing entry falls
back to English, and tests/test_i18n.py fails if a template or script uses a
string that has no Finnish entry. Placeholders look like {name}.
"""

from .personas import PERSONAS
from .policy import CATEGORIES, POLICY_NOTE

LANGS = ("en", "fi")
DEFAULT_LANG = "fi"


def normalize(code) -> str | None:
    code = (code or "").strip().lower()[:2]
    return code if code in LANGS else None


# Pages, navigation, help texts and server messages ------------------------
FI = {
    # Navigation and shell
    "For teachers": "Opettajille",
    "For students": "Opiskelijoille",
    "About the app": "Tietoa sovelluksesta",
    "Assignment check": "Tehtävän tarkistus",
    "Persona review": "Persoonatesti",
    "Can I use AI?": "Saanko käyttää tekoälyä?",
    "Evaluation": "Arviointi",
    "How it works": "Näin se toimii",
    "Open menu": "Avaa valikko",
    "Close menu": "Sulje valikko",
    "Navigation": "Navigointi",
    "Main": "Päävalikko",
    "Live model: {model}": "Kielimalli: {model}",
    "Demo mode: rule-based engine": "Demotila: sääntöpohjainen moottori",
    "Live": "Live",
    "Demo": "Demo",
    "University AI guidelines": "Korkeakoulun tekoälyohjeet",
    "Language": "Kieli",
    "Set AI rules per sub-task": "Tekoälysäännöt osatehtäville",
    "Paste an assignment. The app splits it into sub-tasks, proposes a colour for each, and writes student instructions and an AI-use declaration.":
        "Liitä tehtävänanto. Sovellus jakaa sen osatehtäviin, ehdottaa jokaiselle värin ja kirjoittaa opiskelijaohjeet sekä tekoälyn käyttöilmoituksen.",
    "Test rules with personas": "Testaa säännöt persoonilla",
    "Four synthetic students read your AI rules and point out unclear wording and loopholes before real students see them.":
        "Neljä kuviteltua opiskelijaa lukee tekoälysääntösi ja osoittaa epäselvät kohdat ja porsaanreiät ennen kuin oikeat opiskelijat näkevät ne.",
    "Check before you start": "Tarkista ennen kuin aloitat",
    "Describe your task and how you want to use AI. You get a clear yes, no or ask-your-teacher answer, plus a disclosure statement if you must report the use.":
        "Kuvaa tehtäväsi ja miten haluat käyttää tekoälyä. Saat selvän vastauksen (kyllä, ei tai kysy opettajalta) ja valmiin käyttöilmoituksen, jos käyttö on raportoitava.",
    "Accuracy on 16 test tasks": "Tarkkuus 16 testitehtävällä",
    "Shows how often the classifier picks the correct colour on 16 test tasks with known answers.":
        "Näyttää, kuinka usein luokittelija valitsee oikean värin 16 testitehtävässä, joiden oikea vastaus tiedetään.",
    "Pipeline, sources and limits": "Käsittely, lähteet ja rajoitukset",
    "The problem this app solves, how a request is processed, where the policy text comes from, and what the prototype cannot do.":
        "Mitä ongelmaa sovellus ratkaisee, miten pyyntö käsitellään, mistä ohjeteksti on peräisin ja mitä prototyyppi ei osaa.",
    "Answers come from the language model {model}. Personal data is removed from your text before it is sent.":
        "Vastaukset tulevat kielimallilta {model}. Henkilötiedot poistetaan tekstistäsi ennen lähettämistä.",
    "Demo mode": "Demotila",
    "rule-based": "sääntöpohjainen",
    "No AI key is set, so answers come from simple keyword rules. With a key, a language model writes the answers.":
        "Tekoälyavainta ei ole asetettu, joten vastaukset tulevat yksinkertaisista avainsanasäännöistä. Avaimen kanssa vastaukset kirjoittaa kielimalli.",
    "Personal data is removed before any text leaves this app.":
        "Henkilötiedot poistetaan ennen kuin teksti lähtee sovelluksesta.",
    "This demo uses a live AI model. Open the link you were given, or enter the access code.":
        "Tämä demo käyttää oikeaa tekoälymallia. Avaa saamasi linkki tai syötä pääsykoodi.",
    "Access code": "Pääsykoodi",
    "Save": "Tallenna",
    "Colour key": "Värien selitys",
    "Submit with Ctrl+Enter": "Lähetä: Ctrl+Enter",
    "Help": "Ohje",

    # Assignment check
    "Paste an assignment and get a clear AI rule for every sub-task, based on the university's traffic-light model.":
        "Liitä tehtävänanto, niin saat selvän tekoälysäännön jokaiselle osatehtävälle korkeakoulun liikennevalomallin mukaan.",
    "Colour per sub-task": "Väri osatehtävittäin",
    "Instructions in English and Finnish": "Ohjeet englanniksi ja suomeksi",
    "AI-use declaration": "Tekoälyn käyttöilmoitus",
    "Course": "Kurssi",
    "The course name gives the AI context, for example a design course or a nursing course. You can leave it empty.":
        "Kurssin nimi antaa tekoälylle taustaa, esimerkiksi muotoilun tai hoitotyön kurssi. Kentän voi jättää tyhjäksi.",
    "Optional": "Valinnainen",
    "e.g. Service Design Project": "esim. Palvelumuotoilun projekti",
    "Assignment text": "Tehtävänanto",
    "Paste the assignment exactly as students will see it. Numbered or bulleted sub-tasks give the most precise result, because each one gets its own colour.":
        "Liitä tehtävänanto täsmälleen sellaisena kuin opiskelijat sen näkevät. Numeroidut tai luetelmaviivoin merkityt osatehtävät antavat tarkimman tuloksen, koska jokainen saa oman värinsä.",
    "Use an example": "Käytä esimerkkiä",
    "Paste the assignment as students see it. Numbered sub-tasks give the best result.":
        "Liitä tehtävänanto sellaisena kuin opiskelijat sen näkevät. Numeroidut osatehtävät antavat parhaan tuloksen.",
    "Do not paste student names. Emails, phone numbers and identity codes are removed automatically.":
        "Älä liitä opiskelijoiden nimiä. Sähköpostiosoitteet, puhelinnumerot ja henkilötunnukset poistetaan automaattisesti.",
    "Analyse assignment": "Analysoi tehtävä",
    "Preview": "Esikatselu",
    "One assignment in, a clear AI rule for every sub-task out":
        "Yksi tehtävänanto, selvä tekoälysääntö joka osatehtävälle",
    "Each colour comes with the reason, the guideline point behind it, and examples of allowed and not-allowed use.":
        "Jokaisella värillä on perustelu, ohjeen kohta ja esimerkit sallitusta ja kielletystä käytöstä.",
    "Run the example": "Kokeile esimerkillä",
    "Digital service for student wellbeing": "Digitaalinen palvelu opiskelijoiden hyvinvointiin",
    "4 sub-tasks": "4 osatehtävää",
    "Interview three students and summarise": "Haastattele kolmea opiskelijaa ja tiivistä",
    "Design a prototype in Figma": "Suunnittele prototyyppi Figmassa",
    "Write a 1,500-word design report": "Kirjoita 1 500 sanan raportti",
    "Reflection written in class without notes": "Reflektio luokassa ilman muistiinpanoja",
    "A colour per sub-task": "Väri jokaiselle osatehtävälle",
    "With the reason and the guideline point it rests on.": "Perustelu ja ohjeen kohta, johon väri nojaa.",
    "English and Finnish": "Englanniksi ja suomeksi",
    "Student instructions ready to paste into the course page.":
        "Opiskelijaohjeet valmiina liitettäväksi kurssisivulle.",
    "A template students fill in when they submit their work.":
        "Pohja, jonka opiskelijat täyttävät palauttaessaan työnsä.",
    "Service Design Project": "Palvelumuotoilun projekti",

    # Can I use AI?
    "Can I use AI for this?": "Saanko käyttää tekoälyä tähän?",
    "Describe your task and how you want to use AI. You get a clear answer based on the university's guidelines.":
        "Kuvaa tehtäväsi ja miten haluat käyttää tekoälyä. Saat selvän vastauksen korkeakoulun ohjeiden perusteella.",
    "Instant verdict": "Vastaus heti",
    "What you still need to do": "Mitä sinun pitää vielä tehdä",
    "Disclosure statement to copy": "Käyttöilmoitus kopioitavaksi",
    "What is the task?": "Mikä on tehtävä?",
    "What you have to hand in or do, for example a 1,500-word report, an exam essay or a group presentation.":
        "Mitä sinun pitää palauttaa tai tehdä, esimerkiksi 1 500 sanan raportti, tenttiessee tai ryhmäesitys.",
    "e.g. A 1,500-word report on my design decisions, with academic sources.":
        "esim. 1 500 sanan raportti suunnitteluratkaisuistani, tieteelliset lähteet mukana.",
    "How do you want to use AI?": "Miten haluat käyttää tekoälyä?",
    "Be specific about the tool and the purpose. Checking grammar gets a different answer from writing the first draft.":
        "Kerro tarkasti työkalu ja tarkoitus. Kieliopin tarkistus saa eri vastauksen kuin ensimmäisen luonnoksen kirjoittaminen.",
    "e.g. Ask ChatGPT to suggest a structure for the report.":
        "esim. Pyydän ChatGPT:tä ehdottamaan raportille rakennetta.",
    "Colour set by your teacher": "Opettajan asettama väri",
    "Teachers mark each course or task blue, yellow, green or red. Look in the course page or the assignment brief. If you cannot find it, choose Not sure.":
        "Opettaja merkitsee kurssin tai tehtävän siniseksi, keltaiseksi, vihreäksi tai punaiseksi. Katso kurssisivulta tai tehtävänannosta. Jos et löydä väriä, valitse En tiedä.",
    "If you know it": "Jos tiedät sen",
    "Course colour": "Kurssin väri",
    "Not sure": "En tiedä",
    "Check": "Tarkista",
    "Try a question": "Kokeile kysymystä",
    "Not sure where to start? Pick a common question": "Etkö tiedä, mistä aloittaa? Valitse yleinen kysymys",
    "The form fills in and the check runs, so you can see the kind of answer you get.":
        "Lomake täyttyy ja tarkistus käynnistyy, joten näet, millaisen vastauksen saat.",
    "My learning diary for the practical training course.": "Harjoittelukurssin oppimispäiväkirja.",
    "Check the grammar and spelling of the text I wrote.": "Tarkista kirjoittamani tekstin kielioppi ja oikeinkirjoitus.",
    "Can I check the grammar of my learning diary with AI?": "Saanko tarkistaa oppimispäiväkirjani kieliopin tekoälyllä?",
    "A 1,500-word report explaining my design decisions, with five academic sources.":
        "1 500 sanan raportti suunnitteluratkaisuistani, viisi tieteellistä lähdettä.",
    "Let ChatGPT write the report and then I edit it a little.":
        "Annan ChatGPT:n kirjoittaa raportin, ja muokkaan sitä vähän.",
    "Can AI write my report draft if the course is yellow?":
        "Saako tekoäly kirjoittaa raporttiluonnokseni, jos kurssi on keltainen?",
    "Maturity test essay written in the exam hall.": "Tenttisalissa kirjoitettava kypsyysnäyte.",
    "Use a translator to check my sentences.": "Käytän kääntäjää lauseideni tarkistamiseen.",
    "Can I use a translator in the maturity test?": "Saanko käyttää kääntäjää kypsyysnäytteessä?",
    "Five possible answers": "Viisi mahdollista vastausta",
    "AI required": "Tekoäly pakollinen",
    "The task is built around AI. Use it and report how.":
        "Tehtävä on rakennettu tekoälyn varaan. Käytä sitä ja raportoi, miten.",
    "Allowed · report": "Sallittu · raportoi",
    "Go ahead, and add a disclosure statement to your work.": "Saat käyttää. Lisää työhösi käyttöilmoitus.",
    "Allowed": "Sallittu",
    "Go ahead. No report needed, but you stay responsible for the content.":
        "Saat käyttää. Raportointia ei tarvita, mutta vastaat itse sisällöstä.",
    "Not allowed": "Ei sallittu",
    "The guidelines or the course rules rule this use out.": "Ohjeet tai kurssin säännöt kieltävät tämän käytön.",
    "Ask your teacher": "Kysy opettajalta",
    "The rules do not settle it. You get the exact question to ask.":
        "Säännöt eivät ratkaise asiaa. Saat valmiin kysymyksen opettajalle.",

    # Persona review
    "For teachers · before you publish": "Opettajille · ennen julkaisua",
    "Four synthetic students read your AI rules before real students do.":
        "Neljä kuviteltua opiskelijaa lukee tekoälysääntösi ennen oikeita opiskelijoita.",
    "Unclear wording": "Epäselvät sanamuodot",
    "Loopholes": "Porsaanreiät",
    "Suggested rewrites": "Korjausehdotukset",
    "Four synthetic students": "Neljä kuviteltua opiskelijaa",
    "AI-use instructions for students": "Tekoälyohjeet opiskelijoille",
    "The AI rules you plan to give students. You can send them here from Assignment check with one click.":
        "Tekoälysäännöt, jotka aiot antaa opiskelijoille. Voit lähettää ne tänne Tehtävän tarkistuksesta yhdellä napsautuksella.",
    "Paste the instructions students will read, or send them here from Assignment check.":
        "Liitä ohjeet, jotka opiskelijat lukevat, tai lähetä ne tänne Tehtävän tarkistuksesta.",
    "Personas are a design lens for finding problems early, not a replacement for asking real students.":
        "Persoonat auttavat löytämään ongelmat ajoissa. Ne eivät korvaa oikeiden opiskelijoiden kuulemista.",
    "Run review": "Käynnistä testi",
    "Clarity score": "Selkeyspisteet",
    "Waiting for instructions to read": "Odottaa luettavia ohjeita",

    # Evaluation
    "Quality": "Laatu",
    "How often does the classifier choose the reference colour? {n} tasks from different study fields, each with a reference label.":
        "Kuinka usein luokittelija valitsee viitevärin? {n} tehtävää eri opintoaloilta, jokaisella viiteluokka.",
    "The test tasks are in English.": "Testitehtävät ovat englanniksi.",
    "Accuracy": "Tarkkuus",
    "Confusion matrix": "Sekaannusmatriisi",
    "Consistency across runs": "Johdonmukaisuus ajojen välillä",
    "Runs per case": "Ajoja tapausta kohden",
    "1 run": "1 ajo",
    "3 runs · consistency": "3 ajoa · johdonmukaisuus",
    "Run evaluation": "Aja arviointi",
    "Running…": "Käynnissä…",
    "No results yet": "Ei vielä tuloksia",
    "Run the evaluation to see accuracy, a confusion matrix and every case.":
        "Aja arviointi, niin näet tarkkuuden, sekaannusmatriisin ja jokaisen tapauksen.",

    # How it works
    "About this prototype": "Tietoa prototyypistä",
    "A working prototype that turns a university's published AI guidelines into tools for teachers and students.":
        "Toimiva prototyyppi, joka muuttaa korkeakoulun julkaisemat tekoälyohjeet työkaluiksi opettajille ja opiskelijoille.",
    "DeepSeek, OpenAI or Claude": "DeepSeek, OpenAI tai Claude",
    "Schema-checked JSON": "Skeematarkistettu JSON",
    "Privacy filter": "Tietosuojasuodatin",
    "The problem": "Ongelma",
    "Every course sets its own AI rules, and students keep asking the same question":
        "Jokainen kurssi asettaa omat tekoälysääntönsä, ja opiskelijat kysyvät yhä samaa kysymystä",
    "One model, many courses.": "Yksi malli, monta kurssia.",
    "Universities of applied sciences follow Arene's traffic-light model, and each course sets its own colour.":
        "Ammattikorkeakoulut noudattavat Arenen liikennevalomallia, ja jokainen kurssi valitsee oman värinsä.",
    "Done by hand.": "Käsityönä.",
    "Teachers translate the policy into every assignment themselves, and students ask: can I use AI for this?":
        "Opettajat soveltavat ohjeita jokaiseen tehtävään itse, ja opiskelijat kysyvät: saanko käyttää tekoälyä tähän?",
    "Costly when unclear.": "Epäselvyys maksaa.",
    "Vague instructions lead to accidental misconduct and uneven practice between courses.":
        "Epämääräiset ohjeet johtavat tahattomaan vilppiin ja kirjaviin käytäntöihin kurssien välillä.",
    "What the app does": "Mitä sovellus tekee",
    "Proposes a colour for each sub-task, explains why, and writes student instructions in English and Finnish plus an AI-use declaration.":
        "Ehdottaa jokaiselle osatehtävälle värin, perustelee sen ja kirjoittaa opiskelijaohjeet englanniksi ja suomeksi sekä tekoälyn käyttöilmoituksen.",
    "Open →": "Avaa →",
    "Gives students a direct answer for their own task and intended use, with a disclosure statement when reporting is required.":
        "Antaa opiskelijalle suoran vastauksen omaan tehtävään ja aiottuun käyttöön sekä käyttöilmoituksen, kun raportointi vaaditaan.",
    "Four synthetic students read the instructions to find confusing wording and loopholes before real students do.":
        "Neljä kuviteltua opiskelijaa lukee ohjeet ja etsii epäselvät sanamuodot ja porsaanreiät ennen oikeita opiskelijoita.",
    "Measures how often the classifier picks the reference colour, and how consistent it is across repeated runs.":
        "Mittaa, kuinka usein luokittelija valitsee viitevärin ja kuinka johdonmukainen se on toistetuissa ajoissa.",
    "Pipeline": "Käsittelyvaiheet",
    "Identity codes, emails, phone numbers and IBANs are removed before any text leaves the app.":
        "Henkilötunnukset, sähköpostiosoitteet, puhelinnumerot ja IBAN-numerot poistetaan ennen kuin teksti lähtee sovelluksesta.",
    "One policy text": "Yksi ohjeteksti",
    "The same guidelines go into every prompt, so every answer follows one set of rules.":
        "Samat ohjeet menevät jokaiseen kehotteeseen, joten jokainen vastaus noudattaa samoja sääntöjä.",
    "Schema check": "Skeematarkistus",
    "The model's JSON must match a fixed schema. Colours are an enum, so no other label can appear.":
        "Mallin JSON-vastauksen on vastattava kiinteää skeemaa. Värit ovat kiinteä luettelo, joten muita luokkia ei voi tulla.",
    "Safe display": "Turvallinen näyttö",
    "Results are shown as plain text, never as raw HTML.": "Tulokset näytetään pelkkänä tekstinä, ei koskaan HTML-koodina.",
    "Limitations": "Rajoitukset",
    "The teacher decides": "Opettaja päättää",
    "The app proposes colours and explains them. Course rules stay with the teacher.":
        "Sovellus ehdottaa värejä ja perustelee ne. Kurssin säännöistä päättää opettaja.",
    "Reference labels need review": "Viiteluokat vaativat tarkistusta",
    "The evaluation labels were written by the author and should be checked by teachers.":
        "Arvioinnin viiteluokat on laatinut sovelluksen tekijä, ja opettajien olisi hyvä tarkistaa ne.",
    "Names are not detected": "Nimiä ei tunnisteta",
    "Patterns cannot find names reliably, so users are asked not to paste them.":
        "Hakukuviot eivät löydä nimiä luotettavasti, joten käyttäjiä pyydetään olemaan liittämättä niitä.",
    "Policy text can go stale": "Ohjeteksti voi vanhentua",
    "The summary paraphrases the public guidelines and must be updated when they change.":
        "Tiivistelmä mukailee julkisia ohjeita, ja se on päivitettävä, kun ohjeet muuttuvat.",
    "The four colours": "Neljä väriä",
    "Policy source": "Ohjeiden lähde",
    POLICY_NOTE: "Mukailtu suomalaisen ammattikorkeakoulun julkaisemista tekoälyohjeista, jotka "
                 "perustuvat Arenen liikennevalosuosituksiin. Luettu 4.12.2026.",
    "Independent prototype. Not an official university service.":
        "Itsenäinen prototyyppi. Ei korkeakoulun virallinen palvelu.",
    "Engine": "Moottori",
    "Live: {model} ({how}).": "Käytössä: {model} ({how}).",
    "DeepSeek API, JSON mode with schema validation": "DeepSeek API, JSON-tila ja skeematarkistus",
    "Claude API, structured output": "Claude API, rakenteinen vastaus",
    "OpenAI API, structured outputs": "OpenAI API, rakenteiset vastaukset",
    "Demo mode: rule-based engine. Set DEEPSEEK_API_KEY, OPENAI_API_KEY or ANTHROPIC_API_KEY and restart to use a live model.":
        "Demotila: sääntöpohjainen moottori. Aseta DEEPSEEK_API_KEY, OPENAI_API_KEY tai ANTHROPIC_API_KEY ja käynnistä "
        "sovellus uudelleen, niin vastaukset tulevat kielimallilta.",
    "The interface and the answers are available in English and Finnish. Switch with EN / FI in the menu.":
        "Käyttöliittymä ja vastaukset ovat englanniksi ja suomeksi. Vaihda kieli valikon EN / FI -painikkeista.",

    # Server messages
    "This demo needs an access code. Open the link you were given.":
        "Tämä demo vaatii pääsykoodin. Avaa saamasi linkki.",
    "Too many requests. Please wait a few minutes and try again.":
        "Liikaa pyyntöjä. Odota muutama minuutti ja yritä uudelleen.",
    "Unknown case.": "Tuntematon tapaus.",
    "Unknown course colour.": "Tuntematon kurssin väri.",
    "Please fill in {name}.": "Täytä kenttä: {name}.",
    "{Name} is too long (max {limit} characters).": "{Name} on liian pitkä (enintään {limit} merkkiä).",
    "the assignment text": "tehtävänanto",
    "the course name": "kurssin nimi",
    "the task": "tehtävä",
    "how you want to use AI": "tekoälyn käyttötapa",
    "the instructions": "ohjeteksti",
    "The API key was rejected. Check DEEPSEEK_API_KEY.": "API-avain hylättiin. Tarkista DEEPSEEK_API_KEY.",
    "The API key was rejected. Check ANTHROPIC_API_KEY.": "API-avain hylättiin. Tarkista ANTHROPIC_API_KEY.",
    "The API key was rejected. Check OPENAI_API_KEY.": "API-avain hylättiin. Tarkista OPENAI_API_KEY.",
    "The API key does not have access to this model.": "API-avaimella ei ole pääsyä tähän malliin.",
    "The AI service is busy right now. Try again in a minute.":
        "Tekoälypalvelu on juuri nyt ruuhkautunut. Yritä uudelleen minuutin päästä.",
    "The AI service account has run out of credit.": "Tekoälypalvelun tililtä on loppunut saldo.",
    "The AI service took too long to answer. Try again.": "Tekoälypalvelu vastasi liian hitaasti. Yritä uudelleen.",
    "Could not reach the AI service. Check the internet connection.":
        "Tekoälypalveluun ei saatu yhteyttä. Tarkista internetyhteys.",
    "The answer was too long. Try a shorter text.": "Vastaus oli liian pitkä. Kokeile lyhyempää tekstiä.",
    "The model returned an answer in the wrong format. Please try again.":
        "Malli palautti vastauksen väärässä muodossa. Yritä uudelleen.",
    "The model declined this request. Try rephrasing the text.":
        "Malli kieltäytyi pyynnöstä. Kokeile muotoilla teksti toisin.",
    "The model returned an unreadable answer. Please try again.":
        "Mallin vastausta ei voitu lukea. Yritä uudelleen.",
}

# Strings the browser scripts use (sent to the page as window.I18N) ---------
FI_JS = {
    # app.js
    "The server returned an unexpected response.": "Palvelin palautti odottamattoman vastauksen.",
    "Something went wrong. Please try again.": "Jokin meni vikaan. Yritä uudelleen.",
    "Could not load data from the server.": "Tietoja ei voitu ladata palvelimelta.",
    "Unclear": "Epäselvä",
    "Working…": "Käsitellään…",
    "Copy": "Kopioi",
    "Copied to clipboard": "Kopioitu leikepöydälle",
    "Copy failed. Select the text manually.": "Kopiointi epäonnistui. Valitse teksti käsin.",
    "identity code": "henkilötunnus",
    "identity codes": "henkilötunnusta",
    "IBAN": "IBAN-numero",
    "IBANs": "IBAN-numeroa",
    "email address": "sähköpostiosoite",
    "email addresses": "sähköpostiosoitetta",
    "phone number": "puhelinnumero",
    "phone numbers": "puhelinnumeroa",
    "Removed before analysis: {items}.": "Poistettu ennen analyysia: {items}.",
    "Demo engine · rule-based": "Demomoottori · sääntöpohjainen",
    "None.": "Ei mitään.",
    "Analysing with {model}…": "Analysoidaan mallilla {model}…",
    "Analysing with the demo engine…": "Analysoidaan demomoottorilla…",
    "Help": FI["Help"],
    "Language": FI["Language"],
    "Access code saved": "Pääsykoodi tallennettu",
    # teacher.js
    "Paste the assignment text first.": "Liitä ensin tehtävänanto.",
    "Analysing…": "Analysoidaan…",
    "Share of sub-tasks per colour": "Osatehtävien osuus väreittäin",
    "{n} {colour}": "{Colour}: {n}",
    "Sub-tasks": "Osatehtävät",
    "Proposed colours. You make the final call.": "Ehdotetut värit. Sinä päätät lopullisesti.",
    "Guideline basis: {basis}": "Peruste ohjeissa: {basis}",
    "Allowed": FI["Allowed"],
    "Not allowed": FI["Not allowed"],
    "Student instructions": "Opiskelijaohjeet",
    "Review these instructions with personas": "Testaa nämä ohjeet persoonilla",
    "AI-use declaration template": "Tekoälyn käyttöilmoituksen pohja",
    "Points to decide": "Päätettävät asiat",
    # student.js
    "AI required": FI["AI required"],
    "Allowed · report your use": "Sallittu · raportoi käyttö",
    "Ask your teacher": FI["Ask your teacher"],
    "Describe both the task and how you want to use AI.": "Kuvaa sekä tehtävä että se, miten haluat käyttää tekoälyä.",
    "Checking…": "Tarkistetaan…",
    "What you still need to do": FI["What you still need to do"],
    "Good ways to use AI here": "Hyviä tapoja käyttää tekoälyä tässä",
    "Disclosure statement": "Käyttöilmoitus",
    "Fill in the [blanks]": "Täydennä [hakasulkeiden] kohdat",
    "Your teacher's course instructions always take precedence over this answer.":
        "Opettajasi kurssiohjeet menevät aina tämän vastauksen edelle.",
    # personas.js
    "Loaded from Assignment check. Edit freely before running the review.":
        "Ladattu Tehtävän tarkistuksesta. Muokkaa vapaasti ennen testin käynnistämistä.",
    "Clarity {score}/5": "Selkeys {score}/5",
    "Paste the instructions first.": "Liitä ensin ohjeet.",
    "Personas are reading…": "Persoonat lukevat…",
    "No review returned.": "Arviota ei palautettu.",
    "Confusing": "Epäselvää",
    "Possible loopholes": "Mahdolliset porsaanreiät",
    "No problems found for this persona.": "Tälle persoonalle ei löytynyt ongelmia.",
    "Would ask the teacher": "Kysyisi opettajalta",
    "Overall clarity: {score} / 5": "Kokonaisselkeys: {score} / 5",
    "What to fix before students see the instructions.": "Korjattavat asiat ennen kuin opiskelijat näkevät ohjeet.",
    "Top issues": "Tärkeimmät ongelmat",
    "Suggested rewrites": FI["Suggested rewrites"],
    "Now": "Nyt",
    "Suggested": "Ehdotus",
    # evaluation.js
    "Baseline": "Vertailutaso",
    "Published run": "Julkaistu ajo",
    "No published run for this model yet. Showing the rule-based baseline. Run the evaluation to measure the model.":
        "Tälle mallille ei ole vielä julkaistua ajoa. Näytetään sääntöpohjainen vertailutaso. Aja arviointi, niin malli mitataan.",
    "Classified {done} of {total}…": "Luokiteltu {done}/{total}…",
    "Your run": "Oma ajosi",
    "The run was stopped.": "Ajo keskeytettiin.",
    "Rule-based engine": "Sääntöpohjainen moottori",
    "Accuracy": FI["Accuracy"],
    "{correct} of {total} predictions match": "{correct}/{total} ennustetta osuu oikein",
    "Share of all predictions that match the reference colour for the task.":
        "Niiden ennusteiden osuus, jotka vastaavat tehtävän viiteväriä.",
    "Consistency": "Johdonmukaisuus",
    "Run 3 times per case to measure": "Mittaa ajamalla 3 kertaa tapausta kohden",
    "Cases with the same answer in all {runs} runs": "Tapaukset, joilla sama vastaus kaikissa {runs} ajossa",
    "A language model can answer differently each time. This is the share of cases that got the same colour in all three runs.":
        "Kielimalli voi vastata joka kerta eri tavalla. Tämä on niiden tapausten osuus, jotka saivat saman värin kaikissa kolmessa ajossa.",
    "Cases": "Tapaukset",
    "{runs} runs per case": "{runs} ajoa tapausta kohden",
    "1 run per case": "1 ajo tapausta kohden",
    "Realistic tasks from different study fields, four per colour, each with a reference colour written from the guidelines.":
        "Realistisia tehtäviä eri opintoaloilta, neljä kutakin väriä. Jokaisella on ohjeista johdettu viiteväri.",
    "Avg. time per call": "Keskim. aika / kutsu",
    "Average time for one classification request to the model.": "Yhden luokittelupyynnön keskimääräinen kesto.",
    "Reference ↓ / Predicted →": "Viite ↓ / Ennuste →",
    "Case": "Tapaus",
    "Field": "Ala",
    "Task": "Tehtävä",
    "Reference": "Viite",
    "Predicted": "Ennuste",
    "Model": "Malli",
    "Match": "Osuma",
    "Miss": "Ohi",
    "{s} s in total": "yhteensä {s} s",
    "Confusion matrix": FI["Confusion matrix"],
    "Rows are the correct colours, columns are what the model chose. Numbers on the diagonal are correct; the rest are mix-ups.":
        "Rivit ovat oikeat värit ja sarakkeet mallin valinnat. Lävistäjän luvut ovat oikein, muut ovat sekaannuksia.",
    "Green = correct, red = confused": "Vihreä = oikein, punainen = sekaannus",
    "Recall per colour": "Saanti väreittäin",
    "For each colour, the share of its cases that the model found. Low recall for red would mean prohibited uses slip through.":
        "Kunkin värin tapauksista se osuus, jonka malli löysi. Punaisen matala saanti tarkoittaisi, että kiellettyä käyttöä pääsee läpi.",
    "Share of each colour found": "Löydetty osuus väreittäin",
    "All cases": "Kaikki tapaukset",
    "Hover a task to see the model's reason": "Vie osoitin tehtävän päälle, niin näet mallin perustelun",
    # Study fields in the evaluation set
    "All programmes": "Kaikki koulutusohjelmat",
    "Business": "Liiketalous",
    "Communication": "Viestintä",
    "Design": "Muotoilu",
    "Energy engineering": "Energiatekniikka",
    "Entrepreneurship": "Yrittäjyys",
    "Exchange students": "Vaihto-opiskelijat",
    "Finnish language": "Suomen kieli",
    "ICT": "ICT",
    "Information literacy": "Informaatiolukutaito",
    "Nursing": "Hoitotyö",
    "RDI day": "TKI-päivä",
    "Social services": "Sosiaaliala",
    "Software engineering": "Ohjelmistotekniikka",
    "Statistics": "Tilastotiede",
}


def translate(text: str, lang: str, **values) -> str:
    if lang == "fi":
        text = FI.get(text) or FI_JS.get(text) or text
    return text.format(**values) if values else text


def js_strings(lang: str) -> dict:
    return FI_JS if lang == "fi" else {}


# Colours and personas -------------------------------------------------------
_CATEGORIES_FI = {
    "blue": ("Sininen", "Pakollinen", "Tekoälyä on käytettävä, ja käyttö on raportoitava."),
    "yellow": ("Keltainen", "Sallittu, raportoi", "Tekoälyä saa käyttää, mutta käyttö on raportoitava."),
    "green": ("Vihreä", "Sallittu", "Tekoälyä saa käyttää, eikä käyttöä tarvitse raportoida."),
    "red": ("Punainen", "Kielletty", "Tekoälyä ei saa käyttää."),
}


def categories(lang: str) -> dict:
    if lang != "fi":
        return CATEGORIES
    return {key: {**c, "label": _CATEGORIES_FI[key][0], "name": _CATEGORIES_FI[key][1],
                  "meaning": _CATEGORIES_FI[key][2]}
            for key, c in CATEGORIES.items()}


_PERSONAS_FI = {
    "amira": ("Kansainvälinen tutkinto-opiskelija. Käy töissä 25 tuntia viikossa ja lukee "
              "ohjeita puhelimella vuorojen välissä. Englanti on hänen kolmas kielensä.",
              "Kiire ja lukeminen vieraalla kielellä"),
    "jukka": ("Alanvaihtaja, 41, palasi opiskelemaan 15 vuoden tauon jälkeen. On tuskin "
              "käyttänyt tekoälytyökaluja ja pelkää rikkovansa sääntöä vahingossa.",
              "Vähän kokemusta tekoälystä, pelko vilpistä"),
    "leo": ("Huippuopiskelija, joka optimoi jokaisen tehtävän. Käyttää päivittäin useita "
            "tekoälytyökaluja ja etsii, mihin asti sanamuoto antaa luvan.",
            "Etsii porsaanreikiä"),
    "mai": ("Vaihto-opiskelija yhden lukukauden ajan. Nojaa käännöstyökaluihin eikä ole "
            "varma, lasketaanko kääntäminen tekoälyn käytöksi.",
            "Kääntäminen ja työkalujen rajat"),
}


def personas(lang: str) -> list:
    if lang != "fi":
        return PERSONAS
    return [{**p, "profile": _PERSONAS_FI[p["id"]][0], "lens": _PERSONAS_FI[p["id"]][1]}
            for p in PERSONAS]


# Example texts for the "Use an example" buttons -----------------------------
EXAMPLE_ASSIGNMENT = {
    "en": """\
Course project: Digital service for student wellbeing (5 ECTS)

1. Interview three students about how they look for wellbeing services and write a short summary of what you learned.
2. Design a prototype of a mobile service in Figma based on your findings.
3. Write a 1,500-word report that explains your design decisions and refers to at least five academic sources.
4. Final individual reflection, written in class without notes, about what you learned during the project.""",
    "fi": """\
Kurssiprojekti: Digitaalinen palvelu opiskelijoiden hyvinvointiin (5 op)

1. Haastattele kolmea opiskelijaa siitä, miten he etsivät hyvinvointipalveluja, ja kirjoita lyhyt yhteenveto oppimastasi.
2. Suunnittele löydöstesi pohjalta mobiilipalvelun prototyyppi Figmassa.
3. Kirjoita 1 500 sanan raportti, jossa perustelet suunnitteluratkaisusi ja viittaat vähintään viiteen tieteelliseen lähteeseen.
4. Henkilökohtainen loppureflektio siitä, mitä opit projektin aikana. Kirjoitetaan luokassa ilman muistiinpanoja.""",
}

EXAMPLE_INSTRUCTIONS = {
    "en": """\
AI use in this assignment:
- Interviews and summary: You can use AI to help you plan interview questions. Write the summary yourself.
- Prototype: AI tools are allowed.
- Report: You may use AI for language checking. Do not let AI write the report.
- Final reflection: written in class without AI.""",
    "fi": """\
Tekoälyn käyttö tässä tehtävässä:
- Haastattelut ja yhteenveto: Voit käyttää tekoälyä haastattelukysymysten suunnitteluun. Kirjoita yhteenveto itse.
- Prototyyppi: Tekoälytyökalut ovat sallittuja.
- Raportti: Voit käyttää tekoälyä kielentarkistukseen. Älä anna tekoälyn kirjoittaa raporttia.
- Loppureflektio: kirjoitetaan luokassa ilman tekoälyä.""",
}
