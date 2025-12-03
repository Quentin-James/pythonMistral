import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PromptTechnoStack } from './prompt-techno-stack';

describe('PromptTechnoStack', () => {
  let component: PromptTechnoStack;
  let fixture: ComponentFixture<PromptTechnoStack>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PromptTechnoStack]
    })
    .compileComponents();

    fixture = TestBed.createComponent(PromptTechnoStack);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
