# 🩸 Sekiro Heavy Melee Mod for Deadlock

Mod para **Deadlock** que transforma el golpe cuerpo a cuerpo cargado (Heavy Melee / `Q`) en el icónico **Ataque Peligroso de Sekiro: Shadows Die Twice**:
- 🈲 **Kanji de Peligro ("危")**: Aparece nítido y flotando sobre la cabeza del héroe al cargar el golpe cuerpo a cuerpo completo.
- 🔊 **Audio Oficial de Sekiro**: Sonido de aviso con ganancia amplificada (+8 dB) y duración completa calibrada para que no se corte prematuramente.
- 🧹 **Sin Ruido Visual**: Todas las partículas distractoras por defecto fueron removidas, dejando únicamente el Kanji limpio y centrado.

---

## 📦 Contenido de la Carpeta

- **`pak01_dir.vpk`**: El mod compilado y listo para usar en Deadlock.
- **`Sekiro_Melee_Mod.zip`**: Archivo para distribuir o cargar en **Deadlock Mod Manager**.
- **`build_mod.bat`**: Script para reconstruir el mod con 1 doble clic.
- **`build_full_mod.py`**: Empaquetador VPK autónomo en Python.
- **`extracted/`**:
  - `materials/particle/sekiro_kanji.vtex_c` (Textura DXT5 del Kanji "危").
  - `particles/abilities/melee/melee_heavy_activate_charge.vpcf_c` (Sistema de partículas principal).
  - `particles/abilities/melee/melee_heavy_activate_charge_burst.vpcf_c` (Emisor del Kanji).
  - `sounds/player/melee/shared/charged_melee_full.vsnd_c` (Sonido oficial de Sekiro en formato Source 2 audio).

---

## 🚀 Instalación

1. **Deadlock Mod Manager**: Arrastra `Sekiro_Melee_Mod.zip` dentro del Mod Manager.
2. **Manual**: Copia `pak01_dir.vpk` a tu carpeta de addons de Deadlock (`game/citadel/addons/`).
