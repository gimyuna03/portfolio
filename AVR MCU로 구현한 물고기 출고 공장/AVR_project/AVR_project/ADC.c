#include "Include/__INIT__.h"

void ADC_Init(void){
	/*
	- ADMUX 레지스터 설정
		(1) ADLAR = 1  → ADC 결과를 왼쪽 정렬(ADCH만으로 8비트 읽기 가능)
		(2) REFS0 = 1  → 기준 전압을 AVCC(≈5V)로 설정 (VREF = AVCC)

	- ADCSRA 레지스터 설정
		(1) ADPS2:0 = 111 → ADC 분주비를 128로 설정 (f_ADC = f_CPU / 128)
		                  → ADC 클록 속도 약 115.2kHz (정확도 안정)
		(2) ADIE = 1 → ADC 변환 완료 인터럽트 허용
		(3) ADEN = 1 → ADC 기능 활성화 (Enable)
	*/
	ADC_DDR &= ~(1<<ADC_PORT); // 입력 설정
	ADMUX = (1<<REFS0);
	ADCSRA |= (1<<ADPS2) | (1<<ADPS1) | (1<<ADPS0) | (1<<ADIE) | (1<<ADEN);
}

void ADC_StartConversion(void){
	ADCSRA |= (1<<ADSC);
}