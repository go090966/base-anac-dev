import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatTreeModule, MatTreeNestedDataSource } from '@angular/material/tree';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { NestedTreeControl } from '@angular/cdk/tree';
import { TreeNode } from '@core/models';

@Component({
  selector: 'app-tree-viewer',
  standalone: true,
  imports: [CommonModule, MatTreeModule, MatIconModule, MatButtonModule],
  template: `
    <mat-tree [dataSource]="dataSource" [treeControl]="treeControl" class="tree-viewer">
      <!-- Leaf node -->
      <mat-tree-node *matTreeNodeDef="let node" matTreeNodePadding>
        <button mat-icon-button disabled></button>
        <mat-icon class="node-icon" [class]="node.kind">
          {{ getIcon(node) }}
        </mat-icon>
        <span class="node-label">{{ node.label }}</span>
        <span class="node-meta" *ngIf="node.metadata?.extension">
          .{{ node.metadata.extension }}
        </span>
      </mat-tree-node>

      <!-- Expandable node -->
      <mat-nested-tree-node *matTreeNodeDef="let node; when: hasChild">
        <div class="mat-tree-node">
          <button mat-icon-button matTreeNodeToggle>
            <mat-icon>
              {{ treeControl.isExpanded(node) ? 'expand_more' : 'chevron_right' }}
            </mat-icon>
          </button>
          <mat-icon class="node-icon" [class]="node.kind">
            {{ getIcon(node) }}
          </mat-icon>
          <span class="node-label expandable">{{ node.label }}</span>
          <span class="node-count" *ngIf="node.metadata?.entry_count">
            ({{ node.metadata.entry_count }})
          </span>
        </div>
        <div [class.hidden]="!treeControl.isExpanded(node)">
          <ng-container matTreeNodeOutlet></ng-container>
        </div>
      </mat-nested-tree-node>
    </mat-tree>
  `,
  styles: [`
    .tree-viewer {
      padding: 8px;
    }
    .node-icon {
      margin-right: 8px;
      font-size: 20px;
      width: 20px;
      height: 20px;
      
      &.section { color: #3f51b5; }
      &.folder { color: #ff9800; }
      &.file { color: #607d8b; }
    }
    .node-label {
      font-size: 14px;
      &.expandable { font-weight: 500; }
    }
    .node-meta {
      margin-left: 8px;
      font-size: 12px;
      color: #999;
    }
    .node-count {
      margin-left: 8px;
      font-size: 12px;
      color: #666;
    }
    .hidden { display: none; }
  `],
})
export class TreeViewerComponent {
  treeControl = new NestedTreeControl<TreeNode>(node => node.children);
  dataSource = new MatTreeNestedDataSource<TreeNode>();

  @Input() set tree(nodes: TreeNode[]) {
    this.dataSource.data = nodes || [];
  }

  hasChild = (_: number, node: TreeNode) => !!node.children && node.children.length > 0;

  getIcon(node: TreeNode): string {
    switch (node.kind) {
      case 'section': return 'account_balance';
      case 'folder': return 'folder';
      case 'file': return 'description';
      default: return 'article';
    }
  }
}
