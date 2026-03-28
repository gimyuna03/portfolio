#include "Include/__INIT__.h"

void TIMER0_Init(void) {
	//Fast PWM 모드
	//OC0에서 클리어, TOP에서 세트
	//분주비 1024
	TCCR0;
	TCCR0 = (1<<WGM01) | (1<<WGM00) | (1<<COM01) | (1<<CS02) | (1<<CS00);
	// PWM은 자동 하드웨어 출력(인터럽트 불필요)
}

void TIMER1_Init(void) {
	//CTC 모드
	//분주비 1024
	TCCR1A = 0;
	TCCR1B = 0;
	TCCR1A |= (1<<COM1A1);
	TCCR1B |= (1<<WGM12) | (1<<CS12) | (1<<CS10);
	OCR1A = 43199; // 3초 (=43200번 반복)
	TIMSK |= (1<<OCIE1A);
}

void TIMER3_Init(void){
	//CTC 모드
	//분주비 1024
	TCCR3A = 0;
	TCCR3B = 0;
	TCCR3A |= (1<<COM3A1);
	TCCR3B |= (1<<WGM32) | (1<<CS32) | (1<<CS30);
	OCR3A = 14; // 0.001초 = 1ms
	TIMSK |= (1<<OCIE3A);
}