# Seitsemän havainnon lähdeseuranta

[GitHub Actions](../.github/workflows/seuranta.yml) on ajastettu joka päivälle klo 05.23 UTC. Työn voi käynnistää myös Actions-välilehdeltä. Avaa ajon yhteenveto nähdäksesi jokaisen lähteen tilan. Työn oikeutena on repositorion luku. Se ei lähetä palautetta, avaa asioita tai muuta havaintoja.

[Lähdeluettelossa](lahteet.json) on 19 julkista lähdettä ja 21.12.2026 muodostetut SHA-256-vertailuarvot. Tulokset koskevat [seitsemää havaintoa](../README.md).

- **Ennallaan** tarkoittaa, että poimitun kohdan tiiviste vastaa vertailuarvoa.
- **Muuttunut** ohjaa lukemaan lähteen uudelleen. Myös pelkkä välimerkin muutos voi näkyä tässä.
- **Kohtaa tai linkkiä ei löytynyt** ja **Lukuvirhe** edellyttävät tarkistusta. Esimerkiksi siirtynyt sivu, muuttunut sivurakenne tai verkkohäiriö voi olla syynä.

Komento palauttaa arvon 1, jos yksikin lähde poikkeaa vertailusta tai jää tarkistamatta. Tulos ei kerro, onko ohje oikein tai onko muutos korjannut havaitun ongelman.

## Oma tarkistus

Käytä erillistä Python 3.12 -ympäristöä. Suorita projektin juuresta.

```sh
python -m pip install -r seuranta/requirements.txt
python -B -m unittest discover -s seuranta -v
python -B seuranta/tarkista.py
```

Testit toimivat asennuksen jälkeen ilman verkkoa. Ne näyttävät muun muassa, miten tasan, vähintään ja yli eroavat toisistaan 120 ja 180 minuutin rajoilla. Viimeinen komento hakee julkiset lähteet. Lisää `--tiivisteet`, jos haluat nähdä uudet tiivisteet. Ohjelma ei vaihda niitä itse.

## Mitä verrataan?

[Ohjelma](tarkista.py) poimii tekstikappaleita ja luettelokohtia lähdekohtaisilla hakulausekkeilla. Finlexistä tarkistetaan ajantasaisen säädöksen verkkosivulta pykälän tunniste ja koko säädöksen tekstistä hakulausekkeeseen sopivat kohdat. Kohdistus ei vahvista tekstin oikeusvaikutusta tai pykälän sisäistä numerointia. Kelan sivulta tarkistetaan lisäksi lomakkeen linkki. PDF-tiedostosta verrataan toisen sivun tekstiä. Ylimääräisiä välilyöntejä ja rivinvaihtoja tasataan ennen vertailua.

Valittujen kohtien ulkopuoliset lisäykset, kuvat sekä kirjautuneen käyttäjän näkymät voivat jäädä huomaamatta. Hakulauseke voi osua toiseen samanlaiseen kohtaan. Pelkkä tiiviste ei säilytä vanhaa sivua. Tarkista julkiset lähteet ja niiden soveltuminen ennen johtopäätöksiä.

## Kun sisältö muuttuu

1. Tarkista lähde sekä samaan havaintoon liittyvät vertailukohdat ja kokeile alkuperäistä esimerkkitilannetta.
2. Kirjaa havaintoon päivämäärä, lähteet ja uuden tarkistuksen tulos. Kerro myös mahdollisesta omasta virhetulkinnasta.
3. Päivitä vasta tarkistamiesi kohtien osoitteet, hakulausekkeet ja tiivisteet. Säilytä vanha vertailu Git-historiassa.
4. Aja testit ja lähdevertailu uudelleen.
