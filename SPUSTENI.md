# Trvalé spouštění stahování

Archiv KORDIS na data.brno.cz obsahuje vždy jen **posledních 7 dokončených dní**. Aby se nic neztratilo,
musí `stahni_archiv.py` proběhnout aspoň jednou za 7 dní. Doporučené je spouštět ho **denně**. Výpadek
pak vadí, jen když trvá déle než týden.

Skript potřebuje jen Python 3.8+ bez dalších balíčků. Do jedné složky ho může spouštět víc strojů:
uložený den se nikdy nepřepisuje a soubory se zapisují přes dočasný název. NAS a oba počítače tak
můžou stahovat zároveň a jeden druhého jistit.

Po každém běhu vznikne `<data>/stav.json` (čas, úspěch, chybějící dny) a řádek v `<data>/log/stahovani.log`.

---

## A) Synology NAS (doporučeno)

### 1. Složka a skript

1. V **File Station** vytvoř sdílenou složku, třeba `data`, v ní `zpozdeni-mhd`.
2. Nahraj tam `stahni_archiv.py` (jediný potřebný soubor). Celá cesta pak bude
   `/volume1/data/zpozdeni-mhd/stahni_archiv.py`.
3. Data budou v `/volume1/data/zpozdeni-mhd/data`. Ve Windows je uvidíš jako `\\NAS\data\zpozdeni-mhd\data`.

### 2. Ověř, že je na NAS Python

DSM 7 má systémový `python3`. Zkontroluješ to v **Ovládací panel → Plánovač úloh → Vytvořit →
Naplánovaná úloha → Uživatelem definovaný skript**: jednorázová úloha se skriptem
`python3 --version > /volume1/data/zpozdeni-mhd/python.txt 2>&1`. Spusť ji a podívej se do souboru.
Případně se přihlas přes SSH a spusť `python3 --version`.

### 3. Naplánovaná úloha

**Ovládací panel → Plánovač úloh → Vytvořit → Naplánovaná úloha → Uživatelem definovaný skript**

- *Obecné:* název `zpozdeni-mhd`. Uživatel: tvůj účet, ne `root`, a musí mít zápis do složky.
- *Plán:* denně, **7:00** (archiv se aktualizuje kolem 5:30). Kdo chce jistotu, přidá druhou úlohu
  ve 13:00, další běh je neškodný.
- *Nastavení úlohy → Spustit příkaz:*

  ```sh
  python3 /volume1/data/zpozdeni-mhd/stahni_archiv.py --data /volume1/data/zpozdeni-mhd/data --gtfs
  ```

- Zaškrtni *Odeslat podrobnosti spuštění e-mailem* → *jen když skript skončí neúspěšně*.
  Skript vrací nenulový kód, když se archiv ani po 6 pokusech (asi 30 min) nepodaří stáhnout.

Úlohu jednou spusť ručně (**Spustit**) a zkontroluj `data/stav.json`.

### Varianta bez systémového Pythonu: Container Manager

Pokud `python3` na NAS není, nainstaluj **Container Manager** a v Plánovači úloh použij příkaz
(spouští se jako `root`, protože potřebuje Docker):

```sh
docker run --rm -v /volume1/data/zpozdeni-mhd:/app python:3.12-alpine \
  python /app/stahni_archiv.py --data /app/data --gtfs
```

---

## B) Plánovač úloh Windows (záloha nebo místo NAS)

Úlohu zaregistruj na **obou** počítačích (PC i notebook). Data směřuj do stejné složky na NAS, nebo
do složky synchronizované mezi počítači. Úloha se spustí, i když byl počítač v plánovaný čas vypnutý
(*spustit co nejdřív po zmeškaném spuštění*), a počká na síť.

Z kořene repozitáře v PowerShellu (bez práv správce):

```powershell
.\planovac.ps1 -Data "\\NAS\data\zpozdeni-mhd\data"
```

Bez NAS, do místní složky:

```powershell
.\planovac.ps1 -Data "$env:USERPROFILE\Dokumenty\Práce\Data\Zpoždění MHD\Data"
```

Skript založí úlohu `zpozdeni-mhd`, která běží denně v 7:30 a při každém přihlášení. Kontrola a ruční spuštění:

```powershell
Get-ScheduledTaskInfo -TaskName zpozdeni-mhd
```

```powershell
Start-ScheduledTask -TaskName zpozdeni-mhd
```

Zrušení:

```powershell
Unregister-ScheduledTask -TaskName zpozdeni-mhd -Confirm:$false
```

Úloha běží, jen když je uživatel přihlášený (kvůli přístupu na síťový disk bez uloženého hesla).
Při denním používání aspoň jednoho z počítačů to stačí.

---

## Zpracování

Zpracování (`zpracuj_data.py`, potřebuje pandas a pyarrow) se pouští ručně na PC nebo notebooku nad
stejnou složkou dat. Je rychlé (asi 4 s na den) a jde kdykoli zopakovat:

```powershell
python zpracuj_data.py --data "\\NAS\data\zpozdeni-mhd\data"
```
