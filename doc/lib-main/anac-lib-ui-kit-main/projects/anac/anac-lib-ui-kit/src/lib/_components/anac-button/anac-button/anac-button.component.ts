import { Component, Input } from '@angular/core';
import { ButtonSize } from '../models/button-size';
import { ThemeColor } from '../models/theme-colors';
import { Util } from '../../../util/util';


@Component({
  selector: 'lib-anac-button',
  templateUrl: './anac-button.component.html',
  styleUrls: ['./anac-button.component.scss']
})
export class AnacButtonComponent {
  id = `button-${Util.randomNumber()}`;

  /**
   * Se presente, il pulsante avrà un effetto di trasparenza e non reagirà al click
   */

  @Input() trasparentArrow?: 'left' | 'right';

  @Input()
  get disabled(): boolean {
    return this.disabledProp;
  }
  set disabled(value: boolean) {
    this.disabledProp = Util.coerceBooleanProperty(value);
  }
  private disabledProp = false;

  /**
   * Stabilisce se lo stile del pulsante avrà un contorno.
   * Accetta una espressione booleana o può essere usato come attributo senza valore.
   * Deve funzionare solo in congiunzione con un colore definito, altrimenti l'attributo viene ignorato.
   */
  @Input()
  get outline(): boolean {
    return this.outlineProp;
  }
  set outline(value: boolean) {
    this.outlineProp = Util.coerceBooleanProperty(value);
  }
  private outlineProp = false;

  /**
   * Indica se il pulsante occupa tutta l'ampiezza a sua disposizione.
   */
  @Input()
  get block(): boolean {
    return this.blockProp;
  }
  set block(value: boolean) {
    this.blockProp = Util.coerceBooleanProperty(value);
  }
  private blockProp = false;

  /**
   * Stabilisce il colore del pulsante a seconda delle classi di bootstrap.
   * Può avere valori:
   * <ul>
   * <li> primary
   * <li> secondary
   * <li> danger
   * <li> warning
   * <li> info
   * <li> success
   * <li> light
   * <li> dark
   * </ul>
   */
  @Input()
  get color() {
    return this.colorProp;
  }
  set color(value: ThemeColor) {
    if (value) {
      this.colorProp = value;
    } else {
      this.colorProp = undefined;
    }
  }
  private colorProp;

  /**
   * Indica la grandezza del pulsante. Può assumere i valori:
   * <ul>
   * <li> lg
   * <li> sm
   * <li> xs
   * </ul>
   */
  @Input()
  get size() {
    return this.sizeProp;
  }
  set size(value: ButtonSize) {
    if (value) {
      this.sizeProp = value;
    } else {
      this.sizeProp = undefined;
    }
  }
  private sizeProp;

  get buttonClass() {
    let cssClass = 'btn';

    if (this.color) {
      if (this.outline) {
        cssClass += ` btn-outline-${this.color}`;
      } else {
        cssClass += ` btn-${this.color}`;
      }
    }

    if (this.size) {
      cssClass += ` btn-${this.size}`;
    }

    if (this.block) {
      cssClass += ' btn-block';
    }

    if (this.disabled) {
      cssClass += ' disabled';
    }

    return cssClass;
  }
}
