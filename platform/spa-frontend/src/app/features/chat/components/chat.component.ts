import { Component, OnInit, ViewChild, ElementRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { ChatService } from '@core/services/chat.service';

export interface ChatMessage {
  role: string;
  content: string;
  sources?: any[];
}

@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [
    CommonModule, FormsModule, RouterLink,
    MatCardModule, MatInputModule, MatFormFieldModule, MatButtonModule,
    MatIconModule, MatProgressSpinnerModule,
  ],
  template: `
    <div class="chat-container">
      <div class="chat-header">
        <a [routerLink]="['/collections', collectionId]" class="back-btn">
          <mat-icon>arrow_back</mat-icon>
        </a>
        <div>
          <h2>Chat AI</h2>
          <small>RAG su collezione {{ collectionId | slice:0:8 }}...</small>
        </div>
      </div>

      <div class="messages" #messagesContainer>
        <div class="welcome" *ngIf="messages.length === 0">
          <mat-icon class="welcome-icon">smart_toy</mat-icon>
          <h3>Assistente AI</h3>
          <p>Fai domande sulla tua collezione di Amministrazione Trasparente. L'AI cercherà nei documenti per risponderti.</p>
          <div class="suggestions">
            <button mat-stroked-button (click)="sendSuggestion('Quali sezioni dell\\'Amministrazione Trasparente sono presenti?')">
              Sezioni AT presenti
            </button>
            <button mat-stroked-button (click)="sendSuggestion('Ci sono documenti di bilancio?')">
              Documenti bilancio
            </button>
            <button mat-stroked-button (click)="sendSuggestion('Qual è la struttura della sezione AT?')">
              Struttura AT
            </button>
          </div>
        </div>

        <div *ngFor="let msg of messages" class="message" [class.user]="msg.role === 'user'" [class.assistant]="msg.role === 'assistant'">
          <div class="message-avatar">
            <mat-icon>{{ msg.role === 'user' ? 'person' : 'smart_toy' }}</mat-icon>
          </div>
          <div class="message-content">
            <div class="message-text" [innerHTML]="formatMessage(msg.content)"></div>
            <div class="message-sources" *ngIf="msg.sources && msg.sources.length > 0">
              <small><strong>Fonti:</strong></small>
              <a *ngFor="let src of msg.sources" [href]="src.url" target="_blank" class="source-link">
                {{ src.filename || src.url | slice:0:50 }}
              </a>
            </div>
          </div>
        </div>

        <div *ngIf="streaming" class="message assistant">
          <div class="message-avatar"><mat-icon>smart_toy</mat-icon></div>
          <div class="message-content">
            <div class="message-text">{{ streamBuffer }}<span class="cursor">|</span></div>
          </div>
        </div>
      </div>

      <div class="chat-input">
        <mat-form-field appearance="outline" class="flex-1">
          <input matInput [(ngModel)]="userInput" (keydown.enter)="send()" placeholder="Scrivi un messaggio..." [disabled]="streaming">
        </mat-form-field>
        <button mat-fab color="primary" (click)="send()" [disabled]="streaming || !userInput.trim()">
          <mat-icon>{{ streaming ? 'hourglass_top' : 'send' }}</mat-icon>
        </button>
      </div>
    </div>
  `,
  styles: [`
    .chat-container {
      display: flex; flex-direction: column; height: calc(100vh - 64px);
      max-width: 900px; margin: 0 auto;
    }
    .chat-header {
      display: flex; align-items: center; gap: 12px; padding: 16px;
      border-bottom: 1px solid #eee; background: #fff;
      h2 { margin: 0; } small { color: #999; }
    }
    .back-btn { color: #666; text-decoration: none; display: flex; }
    .messages { flex: 1; overflow-y: auto; padding: 16px; }
    .welcome {
      text-align: center; padding: 48px 0; color: #666;
      .welcome-icon { font-size: 64px; width: 64px; height: 64px; color: #3f51b5; }
      .suggestions { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 16px; }
    }
    .message {
      display: flex; gap: 12px; margin-bottom: 16px; max-width: 80%;
      &.user { margin-left: auto; flex-direction: row-reverse; }
      &.assistant { margin-right: auto; }
    }
    .message-avatar {
      width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
      background: #e0e0e0; flex-shrink: 0;
    }
    .user .message-avatar { background: #3f51b5; mat-icon { color: #fff; } }
    .assistant .message-avatar { background: #e8eaf6; mat-icon { color: #3f51b5; } }
    .message-content {
      background: #f5f5f5; padding: 12px 16px; border-radius: 12px; line-height: 1.5;
    }
    .user .message-content { background: #3f51b5; color: #fff; }
    .message-sources { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
    .source-link {
      font-size: 11px; color: #3f51b5; background: #e8eaf6; padding: 2px 8px;
      border-radius: 4px; text-decoration: none;
      &:hover { background: #c5cae9; }
    }
    .cursor { animation: blink 1s step-end infinite; }
    @keyframes blink { 50% { opacity: 0; } }
    .chat-input {
      display: flex; align-items: center; gap: 12px; padding: 12px 16px;
      border-top: 1px solid #eee; background: #fff;
      .flex-1 { flex: 1; margin-bottom: -1.25em; }
    }
  `],
})
export class ChatComponent implements OnInit {
  @ViewChild('messagesContainer') messagesContainer!: ElementRef;

  collectionId = '';
  userInput = '';
  messages: ChatMessage[] = [];
  streaming = false;
  streamBuffer = '';

  constructor(
    private route: ActivatedRoute,
    private chatService: ChatService,
  ) {}

  ngOnInit() {
    this.collectionId = this.route.snapshot.paramMap.get('collectionId') || '';
  }

  sendSuggestion(text: string) {
    this.userInput = text;
    this.send();
  }

  send() {
    const text = this.userInput.trim();
    if (!text || this.streaming) return;

    this.messages.push({ role: 'user', content: text });
    this.userInput = '';
    this.streaming = true;
    this.streamBuffer = '';

    this.chatService.chat(this.collectionId, this.messages).subscribe({
      next: (res: any) => {
        this.messages.push({
          role: 'assistant',
          content: res.response || res.text || '',
          sources: res.sources || [],
        });
        this.streaming = false;
        this.scrollToBottom();
      },
      error: () => {
        this.messages.push({ role: 'assistant', content: 'Errore nella generazione della risposta.' });
        this.streaming = false;
      },
    });

    setTimeout(() => this.scrollToBottom(), 100);
  }

  formatMessage(text: string): string {
    return text.replace(/\n/g, '<br>');
  }

  private scrollToBottom() {
    setTimeout(() => {
      if (this.messagesContainer) {
        const el = this.messagesContainer.nativeElement;
        el.scrollTop = el.scrollHeight;
      }
    }, 50);
  }
}
