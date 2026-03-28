#include "Include/__INIT__.h"

//void Button_Init(void){
	//// 입력으로 설정
	//BUTTON_DDR &= ~((1<<PORTG0) | (1<<PORTG1) | (1<<PORTG2) | (1<<PORTG3));
//}

void Button_Init(void) {
	DDRD &= 0xF3; // 입력 설정
	DDRE &= 0xCF;
	EIMSK |= (1<<INT2) | (1<<INT3) | (1<<INT4) | (1<<INT5);
	EICRA |= (1<<ISC21) | (1<<ISC31); //하강 엣지
	EICRB |= (1<<ISC41) | (1<<ISC51); //하강 엣지
}

uint8_t Read_Button(void){
	uint8_t pre_button, now_button;
	
	pre_button = PING & 0x0f; // 눌린 곳만 1로 설정
	_delay_ms(20); // 디바운싱
	now_button = PING & 0x0f;
	if(pre_button == now_button){
		while(PING & 0x0f); // 버튼이 완전히 떨어질 때까지 대기
		if (now_button && ((now_button & (now_button - 1)) == 0)) {
			return now_button; // 버튼이 하나만 눌린 경우만 허용
		}
	}
	return 0; //버튼 안눌렸을 때
}