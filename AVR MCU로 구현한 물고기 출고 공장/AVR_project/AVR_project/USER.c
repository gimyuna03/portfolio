#include "Include/__INIT__.h"

void SIGN_UP() {
	char user_id[11];
	char user_pw[13];
	char user_name[31];
	char response[32];
	
	USART_SEND("\r\n[System] SIGN IN Selected.\n\r");
	USART_Flush();
	
	USART_SEND("Enter new userID (5-10 chars): \n\r");
	USART_Flush();
	USART_RECEIVE(user_id, sizeof(user_id));
	USART_Flush();
	
	USART_SEND("Enter password (8-12 chars, include letters/numbers/symbols !@#$%^&*): ");
	USART_Flush();
	USART_RECEIVE(user_pw, sizeof(user_pw));
	USART_Flush();
	
	USART_SEND("Enter your name: ");
	USART_Flush();
	USART_RECEIVE(user_name, sizeof(user_name));
	USART_Flush();
	
	USART_SEND("\r\n[System] Registration Complete!\r\n");
	USART_Flush();
	
	// PC로 송신
	USART_SEND("SIGNUP,");
	USART_SEND(user_id);
	USART_SEND(",");
	USART_SEND(user_pw);
	USART_SEND(",");
	USART_SEND(user_name);
	USART_SEND("\n");
	
	USART_RECEIVE(response, sizeof(response));
	USART_Flush();
	
	if(strstr(response, "SIGNUP_OK")) {
		USART_SEND("[System] Registration successful!\r\n");
		} else if (strstr(response, "ERROR_FORMAT")) {
		USART_SEND("[ERROR] Invalid input: Check ID and password format.\r\n");
		} else if (strstr(response, "DUPLICATE_ID")) {
		USART_SEND("[ERROR] This userID already exists.\r\n");
		} else {
		USART_SEND("[ERROR] Unknown response from server.\r\n");
	}
	
	USART_SEND("\r\nReturning to main menu...\r\n");
	USART_Flush();
	_delay_ms(1000);
}

void LOG_IN(){
	char user_id[11];
	char user_pw[13];
	char response[31];
	
	USART_SEND("\r\n[System] LOG IN Selected.\r\n");
	
	USART_SEND("Enter your userID: ");
	USART_Flush();
	USART_RECEIVE(user_id, sizeof(user_id));
	
	USART_SEND("Enter your password: ");
	USART_Flush();
	USART_RECEIVE(user_pw, sizeof(user_pw));
	USART_Flush();
	
	USART_SEND("\r\n[System] Sending login data...\r\n");
	USART_Flush();
	
	// PC로 송신
	USART_SEND("LOGIN");
	USART_SEND(",");
	USART_SEND(user_id);
	USART_SEND(",");
	USART_SEND(user_pw);
	USART_SEND("\n");
	
	USART_RECEIVE(response, sizeof(response));
	USART_Flush();
	
	if (strstr(response, "LOGIN_OK")) {
		islogin = true;
		USART_SEND("[System] Login successful! Welcome back.");
		} else if (strstr(response, "LOGIN_FAIL")) {
		USART_SEND("[ERROR] Invalid ID or password. Please try again.\r\n");
		} else {
		USART_SEND("[ERROR] Unknown response from server.\r\n");
	}
	
	USART_SEND("\r\nReturning to main menu...\r\n");
	USART_Flush();
	_delay_ms(1000);
}

void LOG_OUT() {
	char response[31];
	
	USART_SEND("\r\n[System] LOG OUT Selected.\r\n");
	
	USART_SEND("LOGOUT\r\n");
	USART_Flush();
	
	USART_RECEIVE(response, sizeof(response));
	USART_Flush();
	
	if (strstr(response, "LOGOUT_OK")) {
		islogin = false;
		USART_SEND("[System] You have been successfully logged out.\r\n");
	} else if (strstr(response, "ERROR_LOGGED_OUT")) {
		USART_SEND("[ERROR] Already logged out. Please log in first.\r\n");
	} else if (strstr(response, "ERROR_NOTHING")) {
		USART_SEND("[ERROR] No active user found. Please log in first.\r\n");
	} else if (strstr(response, "ERROR_DB")) {
		USART_SEND("[ERROR] Database operation failed.\r\n");
	} else {
		USART_SEND("[ERROR] Unknown response from server.\r\n");
	}

	USART_SEND("\r\nReturning to main menu...\r\n");
	USART_Flush();
	_delay_ms(1000);
}

void Display_LOG(){
	char response[128];
	
	USART_SEND("\r\n[System] Displaying logs...\r\n");
	
	USART_SEND("LOGREQUEST\n");
	
	USART_RECEIVE(response, sizeof(response));
	
	if (strstr(response, "NO_LOGS")) {
		USART_SEND("[System] No logs found in database.\r\n");
	}
	
	USART_SEND("\r\nReturning to main menu...\r\n");
	USART_Flush();
	_delay_ms(1000);
}

void Display_DATA() {
	char response[256];
	
	USART_SEND("\r\n[System] Loading data from DB...\r\n");
	
	USART_SEND("DATAREQUEST\n");
	
	USART_RECEIVE(response, sizeof(response));
	
	if (strstr(response, "NO_DATA")) {
		USART_SEND("[System] No user data found in database.");
	}

	USART_SEND("\r\nReturning to main menu...\r\n");
	USART_Flush();
	_delay_ms(1000); 
}