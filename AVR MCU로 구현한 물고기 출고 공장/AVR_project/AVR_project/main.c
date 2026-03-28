#include "Include/__INIT__.h"

const uint8_t wave_pattern[4] = {0x01, 0x02, 0x04, 0x08};
const uint8_t full_pattern[4] = {0x03, 0x06, 0x0C, 0x09};
const uint8_t half_pattern[8] = {0x09, 0x08, 0x0C, 0x04, 0x06, 0x02, 0x03, 0x01};

const int TEMPPattern[3] = {-10, 0, 10};

volatile bool adc_flag = false;
volatile uint16_t adc_data = 0;

volatile int fish_count = 0;

volatile bool temp_flag = false;
static uint8_t t_index = 0;

volatile bool islogin = false;
volatile bool isrunning = false;
volatile bool backtoMenu = false;

const int cds_threshold = 5;

volatile bool finish_pending = false;

volatile uint32_t millis_counter = 0;
volatile uint32_t last_time_INT2 = 0;
volatile uint32_t last_time_INT3 = 0;
volatile uint32_t last_time_INT4 = 0;
volatile uint32_t last_time_INT5 = 0;

ISR(TIMER1_COMPA_vect) { // 3초
	if (isrunning) {
		if (TEMPPattern[t_index] < 0) {
			OCR0 = 51;
			// BLUE
			PORTB &= ~((1<<PORTB5)|(1<<PORTB6)|(1<<PORTB7));

			PORTB &= (1<<PORTB5); // BLUE ON
			} else if (TEMPPattern[t_index] < 10) {
			OCR0 = 128;
			PORTB &= ~((1<<PORTB5)|(1<<PORTB6)|(1<<PORTB7));

			PORTB &= (1<<PORTB6); // GREEN ON
			} else {
			OCR0 = 204;
			PORTB &= ~((1<<PORTB5)|(1<<PORTB6)|(1<<PORTB7));

			PORTB &= (1<<PORTB7); // RED ON
		}
	}
	
	t_index++;
	if (t_index >= 3) { t_index = 0; }
}

ISR(TIMER3_COMPA_vect) {// 0.001초
	millis_counter++;
}

ISR(ADC_vect) {
	adc_data = ADCW;
	adc_flag = 1;
	ADCSRA |= (1<<ADSC);
}

ISR(INT2_vect) {
	if (!islogin || isrunning) return;
	USART_SEND("[Factory] Plant started!\r\n");
	isrunning = true;
	_delay_ms(500);
}

ISR(INT3_vect) {
	//uint32_t now = millis_counter;
	//if ((now - last_time_INT3) < 200) return;
	//last_time_INT3 = now;
	
	if (!isrunning) return;
	USART_SEND("[Factory] Stop signal received. Finishing current fish...\r\n");
	isrunning = false;
	finish_pending = true;
	backtoMenu = true;
	_delay_ms(500);
}

ISR(INT4_vect) {
	//uint32_t now = millis_counter;
	//if ((now - last_time_INT4) < 200) return;
	//last_time_INT4 = now;
	
	if(!isrunning) return;
	char data[30];
	sprintf(data, "UPLOAD,%d", fish_count);
	USART_SEND("[Factory] Uploading production data...\r\n");
	USART_SEND(data);
	_delay_ms(500);
}

ISR(INT5_vect) {
	//uint32_t now = millis_counter;
	//if ((now - last_time_INT5) < 200) return;
	//last_time_INT5 = now;
	
	USART_SEND("[System] wait...\r\n");
	isrunning = false;
	finish_pending = true;
	backtoMenu = true;
	_delay_ms(500);
}

void __Init__(void) {
	LCD_Init();
	STEP_Init();
	TEMP_Init();
	TIMER0_Init();
	TIMER1_Init();
	ADC_Init();
	ADC_StartConversion();
	Button_Init();
	USART_Init();
	unsigned char dummy;
	while (UCSR0A & (1<<RXC0)) dummy = UDR0;
	DDRB |= (1<<PORTB4);
	DDRB |= (1<<PORTB7);  // 입력
	DDRB |= (1<<PORTB6);
	DDRB |= (1<<PORTB5);
	PORTE |=  ((1<<PINE2)|(1<<PINE3)|(1<<PINE4)|(1<<PINE5)); // 풀업
	DDRA |= 0xF0;
	
	USART_Flush();
	
	sei();
}

void MENU(void) {
	USART_SEND("\r\r"
	"===== WELCOME! Fish Processing Plant =====\n\r"
	"1. SIGN IN\n\r"
	"2. LOG IN\n\r"
	"3. LOG OUT\n\r"
	"4. Check LOG\n\r"
	"5. Road Data\n\r"
	"! Note: Please log in first to access other menus.\n\r"
	"Select a menu option(number): ");
}

void ExecuteOption(int option) {
	switch (option) {
		case 1:
			SIGN_UP();
			backtoMenu = false;
			break;
		case 2:
			LOG_IN();
			backtoMenu = false;
			break;
		case 3:
			LOG_OUT();
			backtoMenu = false;
			break;
		case 4:
			Display_LOG();
			backtoMenu = false;
			break;
		case 5:
			Display_DATA();
			backtoMenu = false;
			break;
		default: {
			backtoMenu = false;
			USART_SEND("\r\n[Error] Invalid option. Please choose 1~5.\r\n");
			break;
		}
	}
}

int main(void) {
	//__Init__();
	//USART_Flush();
	//
	//char answer[5];
	//uint8_t btn;
	//
	//USART_Flush();
	//_delay_ms(500);
	//LCD_Clear_all();
	//while (1) {
		//MENU(); // 메뉴 표시
		//USART_Flush();
		//USART_RECEIVE(answer, sizeof(answer)); // 사용자 입력 받기
//
		//int option = atoi(answer); // 문자열을 정수로 변환
		//ExecuteOption(option);
		//
		//if (!islogin || backtoMenu) {backtoMenu = false; continue;}
		//USART_SEND("Press a button to perform an action:\r\n");
		//USART_SEND("→ Button 1: Start Plant\r\n");
		//USART_SEND("→ Button 2: Stop Plant\r\n");
		//USART_SEND("→ Button 3: Upload Data\r\n");
		//USART_SEND("→ Button 4: Back to Menu\r\n\r\n");
		//
		//while (islogin) {
			//if(finish_pending) {
				//cli();
				//LCD_ClearLine(0);
				//LCD_String("Finishing...");
				//StepRun(full_pattern, sizeof(full_pattern), 1, 2);
				//_delay_ms(500);
//
				//char data[30];
				//sprintf(data, "UPLOAD,%d", fish_count);
				//USART_SEND("[Factory] Uploading last fish data...\r\n");
				//USART_SEND(data);
				//finish_pending = false;
				//sei();
				//_delay_ms(1000);
			//}
			//
			//if (backtoMenu) {
				//break;
			//}
			//
			//if (isrunning) {
				//if ((adc_data < cds_threshold) && (adc_data >= 0)) {
					//fish_count++;
					//
					//USART_SEND("[Factory] Fish detected! Conveyor moving...\r\n");
					//StepRun(full_pattern, sizeof(full_pattern), 1, 2);
					//
					//_delay_ms(1000);
					//LCD_Clear_all();
					//char buf[20];
					//LCD_SetCursor(0, 0);
					//sprintf(buf, "Fish: %d EA", fish_count);
					//LCD_String(buf);
					//_delay_ms(1000);
					//
					////LCD_ClearLine(0);
					////LCD_String("Conveyor moving");
					////StepRun(full_pattern, sizeof(full_pattern), 1, 2);
					////
					////LCD_ClearLine(0);
					////LCD_String("Out for Delivery");
					////_delay_ms(1000);
				//}
			//}
		//}
	//}
	
	//LCD_Clear_all();
	
	// LCD의 이상으로 TEMP는 따로 실행 및 출력
	__Init__();
	TEMP_Init();
	while(1) {
		LCD_Clear_all();
		TEMP_ReadByte();
	}
}