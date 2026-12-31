# Farcraft · recursos

Paquete de recursos del servidor Farcraft con los objetos especiales de la tienda.

- `java/`: paquete para Java 1.21.4 (formato 46). Se descarga solo al entrar al servidor.
- `bedrock/`: paquete para Bedrock (lo sirve Geyser) y `farcraft_mappings.json` para `custom_mappings`.
- `herramientas/`: scripts que dibujan las texturas y montan los paquetes.

Todas las texturas son originales.

## Créditos

- **Espada del Héroe Olvidado** (`java/assets/farcraft/models/item/espada_heroe.json`): modelo
  "Sword of the Forgotten Hero" de **tinyslimestudio**
  (https://blockbenchworkshop.com/model/tinyslimestudio/sword-of-the-forgotten-hero),
  licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Cambios: convertido de Blockbench a modelo de ítem de Java 1.21.4, escalado a 0,75 para caber en
  los límites del formato, y las rotaciones no admitidas por Java redondeadas a múltiplos de 22,5°
  (con giros de 90° aplicados al cubo). Original en `fuentes/`.
- **Capucha Celestial** (`java/assets/farcraft/models/item/capucha_celestial.json`): parte de la cabeza del
  modelo "Heavenly Mantle" de **@eanncrod**
  (https://blockbenchworkshop.com/model/eanncrod/heavenly-mantle),
  licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Cambios: la capucha (grupo armorHead) se usa como casco 3D; las texturas del cuerpo, brazos, piernas y botas se reescalan a las capas planas de armadura (gecko2armor.py); convertida de GeckoLib a modelo de ítem de Java 1.21.4
  para llevar en la cabeza, escalada para caber en los límites del formato y con las rotaciones no admitidas
  redondeadas a múltiplos de 22,5°. Original en `fuentes/`.
- **Conjuntos Kintsugi, del Segador Custodio y del Juggernaut** (modelos de BetterModel unidos al paquete
  en `assets/bettermodel/`): modelos "Kintsugi Armor"
  (https://blockbenchworkshop.com/model/eanncrod/kintsugi-armor), "Warded Reaver Armor"
  (https://blockbenchworkshop.com/model/eanncrod/warded-reaver-armor) y "Juggernaut"
  (https://blockbenchworkshop.com/model/eanncrod/juggernaut) de **@eanncrod**,
  licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Cambios: la armadura se monta sobre un esqueleto de jugador para BetterModel, con las coordenadas de
  textura recortadas al tamaño de la imagen y una copia sin cabeza para la vista en primera persona.
