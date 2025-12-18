import { Component } from '@angular/core';
import {
  IonItem,
  IonLabel,
  IonList,
  IonListHeader,
  IonTextarea,
  IonTitle
} from '@ionic/angular/standalone';
import {NgIf, NgForOf} from '@angular/common';

@Component({
  selector: 'app-prompt-page',
  imports: [
    IonTitle,
    IonList,
    IonTextarea,
    IonItem,
    IonLabel,
    IonListHeader,
    NgIf,
    NgForOf
  ],
  templateUrl: './prompt-page.html',
  styleUrls: ['./prompt-page.css'],
})

export class PromptPageComponent {
  selectedFile: 'frontend' | 'backend' | 'both' | null = null;

  frontendFrameworks = ['Angular', 'React', 'Vue', 'Svelte', 'Ember', 'Vanilla JS'];
  backendFrameworks = ['NestJS (Node/TypeScript)', 'ASP.NET Core (C#)', 'Express (Node)', 'Django (Python)', 'Flask (Python)', 'Spring Boot (Java)', 'Ruby on Rails'];
  bothFrameworks = ['Angular + NestJS', 'React + Express', 'Vue + ASP.NET Core', 'Full C# (.NET) stack (Blazor + ASP.NET)'];

  setSelectedFile(val: 'frontend' | 'backend' | 'both') {
    this.selectedFile = val;
  }
  //compare past url and current url to see if changed
}
