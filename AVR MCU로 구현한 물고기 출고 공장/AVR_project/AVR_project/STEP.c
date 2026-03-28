#include "Include/__INIT__.h"

void StepRun(const uint8_t *pattern, uint8_t length, int direction, uint8_t cycles) {
	for(uint8_t c=0; c<cycles; c++) {
		if(direction > 0) { // 정방향
			for(int i=0; i<length; i++) {
				STEP_PORT = pattern[i];
				_delay_ms(STEP_DELAY);
			}
		}
		else { // 역방향
			for(int i=0; i<length; i++) {
				STEP_PORT = pattern[i];
				_delay_ms(STEP_DELAY);
			}
		}
	}
}

void STEP_Init(void) {
	STEP_DDR |= 0x0F;
}