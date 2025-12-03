import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ArchitectureScheme } from './architecture-scheme';

describe('ArchitectureScheme', () => {
  let component: ArchitectureScheme;
  let fixture: ComponentFixture<ArchitectureScheme>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ArchitectureScheme]
    })
    .compileComponents();

    fixture = TestBed.createComponent(ArchitectureScheme);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
