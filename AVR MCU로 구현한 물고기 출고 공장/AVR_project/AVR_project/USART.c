#include "Include/__INIT__.h"

void USART_Init(void){
	//DDRE |= (1<<PORTE1) | (~(1<<PORTE0));
	DDRE |= (1<<PORTE1);   // TX 핀 출력
	DDRE &= ~(1<<PORTE0);  // RX 핀 입력
	UCSR0A = 0x00;
	UCSR0B = (1 << RXEN0) | (1 << TXEN0);
	UCSR0C|= (1 << UCSZ01) | (1 << UCSZ00);
	UBRR0H = 0x00;
	UBRR0L = 0x07;
}

void USART_TX(unsigned char data){ // 송신
	while(!(UCSR0A & 0x20)); // 송신 버퍼가 빌때까지 대기
	UDR0 = data;
}

char USART_RX(void){ // 수신
	while(!(UCSR0A & 0x80)); // 수신완료 될 때까지 대기
	return UDR0;
}

void USART_SEND(char* str){ // 문자열 송신
	while(*str){ // NULL 일때까지 반복
		USART_TX(*str++); //*str 후에 str++ 시행
	}
}

void USART_RECEIVE(char* buff, int size){ // 문자열 수신
	char c;
	int count = 0;
	
	while(1){
		c = USART_RX(); //한글자씩 수신
		
		if(c == '\n' || c == '\r'){ //마지막 문자인 경우
			buff[count] = '\0'; //문자열 버퍼 끝에 '\n' 추가
			break;
		}
		else if(count < size - 1){ // name 일땐 9, password 일땐 4 등등
			 buff[count] = c;
			 count++;
		}
		// 버퍼 초과 방지 (자동 종료)
		else {
			buff[count] = '\0';
			USART_SEND("\r\n[Warning] Input overflow.\r\n");
			break;
		}
	}
}

// USART 버퍼 비우기 함수
void USART_Flush(void) {
	unsigned char dummy;
	while (UCSR0A & (1 << RXC0)) dummy = UDR0;
}