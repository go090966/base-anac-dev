import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'reduce'
})
export class ReducePipe implements PipeTransform {
  /**
   * Reduce pipe to aggregate array values
   * Usage:
   *   {{ items | reduce: 'fieldName' : initialValue }}
   *   {{ items | reduce: 'fieldName' : 0 : 'sum' }}
   *   {{ items | reduce: 'fieldName' : 0 : 'max' }}
   *   {{ items | reduce: 'fieldName' : 0 : 'min' }}
   *   {{ items | reduce: 'fieldName' : 0 : 'avg' }}
   */
  transform(items: any[], fieldName: string, initialValue: any = 0, operation: string = 'sum'): any {
    if (!items || !Array.isArray(items) || items.length === 0) {
      return initialValue;
    }

    if (!fieldName) {
      return initialValue;
    }

    switch (operation.toLowerCase()) {
      case 'sum':
        return items.reduce((acc, item) => {
          const value = this.getNestedProperty(item, fieldName);
          return acc + (typeof value === 'number' ? value : 0);
        }, initialValue);

      case 'max':
        return items.reduce((acc, item) => {
          const value = this.getNestedProperty(item, fieldName);
          const numValue = typeof value === 'number' ? value : 0;
          return Math.max(acc, numValue);
        }, initialValue);

      case 'min':
        return items.reduce((acc, item) => {
          const value = this.getNestedProperty(item, fieldName);
          const numValue = typeof value === 'number' ? value : Infinity;
          return Math.min(acc, numValue);
        }, initialValue === 0 ? Infinity : initialValue);

      case 'avg':
      case 'average':
        const sum = items.reduce((acc, item) => {
          const value = this.getNestedProperty(item, fieldName);
          return acc + (typeof value === 'number' ? value : 0);
        }, 0);
        return items.length > 0 ? sum / items.length : initialValue;

      case 'concat':
        return items.reduce((acc, item) => {
          const value = this.getNestedProperty(item, fieldName);
          return acc + (value ? value.toString() : '');
        }, initialValue);

      default:
        return initialValue;
    }
  }

  /**
   * Get nested property from object
   * e.g., 'user.address.city' -> obj.user.address.city
   */
  private getNestedProperty(obj: any, path: string): any {
    if (!obj || !path) return undefined;
    
    const keys = path.split('.');
    let value = obj;
    
    for (const key of keys) {
      if (value && typeof value === 'object' && key in value) {
        value = value[key];
      } else {
        return undefined;
      }
    }
    
    return value;
  }
}
