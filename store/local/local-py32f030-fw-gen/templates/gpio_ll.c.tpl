/* ============================================================
 * LL GPIO 初始化骨架（PY32F030）
 * 硬规矩：先写 ODR、再切 MODER；按用户模板改，不补驱动/应用层。
 * ============================================================ */

#include "main.h"
#include "board_config.h"
#include "gpio.h"

static void pin_output(GPIO_TypeDef *port, uint32_t pin, uint32_t init_high)
{
    /* 先定电平，再切输出模式——避免切模式瞬间复位默认值误动作 */
    if (init_high) {
        LL_GPIO_SetOutputPin(port, pin);
    } else {
        LL_GPIO_ResetOutputPin(port, pin);
    }
    LL_GPIO_SetPinMode(port, pin, LL_GPIO_MODE_OUTPUT);
    LL_GPIO_SetPinOutputType(port, pin, LL_GPIO_OUTPUT_PUSHPULL);
    LL_GPIO_SetPinSpeed(port, pin, LL_GPIO_SPEED_FREQ_LOW);
    LL_GPIO_SetPinPull(port, pin, LL_GPIO_PULL_NO);
}

static void pin_input(GPIO_TypeDef *port, uint32_t pin, uint32_t pull)
{
    LL_GPIO_SetPinMode(port, pin, LL_GPIO_MODE_INPUT);
    LL_GPIO_SetPinPull(port, pin, pull);
}

static void pin_analog(GPIO_TypeDef *port, uint32_t pin)
{
    LL_GPIO_SetPinMode(port, pin, LL_GPIO_MODE_ANALOG);
    LL_GPIO_SetPinPull(port, pin, LL_GPIO_PULL_NO);
}

static void pin_af(GPIO_TypeDef *port, uint32_t pin, uint32_t af, uint32_t pull)
{
    LL_GPIO_SetPinPull(port, pin, pull);
    if (pin <= LL_GPIO_PIN_7) {
        LL_GPIO_SetAFPin_0_7(port, pin, af);
    } else {
        LL_GPIO_SetAFPin_8_15(port, pin, af);
    }
    LL_GPIO_SetPinMode(port, pin, LL_GPIO_MODE_ALTERNATE);
}

void gpio_init(void)
{
    LL_AHB1_GRP1_EnableClock(LL_AHB1_GRP1_PERIPH_GPIOA |
                             LL_AHB1_GRP1_PERIPH_GPIOB |
                             LL_AHB1_GRP1_PERIPH_GPIOF);

    /* 输出：第二个参数是"关断态电平"，按负载极性填，不一律 0 */
    pin_output(TFT_EN_PORT, TFT_EN_PIN, 1);      /* 高=关屏 */
    pin_output(HEAT_PWM_PORT, HEAT_PWM_PIN, 0);  /* 低=关断 */
    pin_output(RGB_EN_PORT, RGB_EN_PIN, 0);      /* 低=断电 */

    /* 输入：咪头无上下拉；按键上拉 */
    pin_input(KEY_MI_PORT, KEY_MI_PIN, LL_GPIO_PULL_NO);
    pin_input(PIN_KEY_PORT, PIN_KEY_PIN, LL_GPIO_PULL_UP);
    pin_analog(HEAT_TEST_PORT, HEAT_TEST_PIN);   /* 或数字输入+EXTI，按测阻阶段切 */

    /* AF：查 pinout 表核对复用号 */
    pin_af(LED_DIN_PORT, LED_DIN_PIN, LED_DIN_AF, LL_GPIO_PULL_NO);
    pin_af(UART_TX_PORT, UART_TX_PIN, UART_TX_AF, LL_GPIO_PULL_NO);
    pin_af(UART_RX_PORT, UART_RX_PIN, UART_RX_AF, LL_GPIO_PULL_UP);
}

void gpio_exti_init(void)
{
    /* 尾号必须互斥：0/3/5/7 可同时用；同尾号只能一个 GPIO 源 */
    LL_SYSCFG_SetEXTISource(LL_SYSCFG_EXTI_PORTE, LL_SYSCFG_EXTI_LINE0);
    LL_EXTI_EnableIT_0_31(LL_EXTI_LINE_0);
    LL_EXTI_EnableRisingTrig_0_31(LL_EXTI_LINE_0);

    /* ISR 只置事件标志并清挂起，消抖/状态机放主循环 */
    NVIC_EnableIRQ(EXTI0_1_IRQn);
}

void gpio_enter_stop(void)
{
    /* 输出脚复位到关断态；数据/SPI 脚切模拟高阻；只保留 EXTI 唤醒 */
    pin_output(TFT_EN_PORT, TFT_EN_PIN, 1);
    pin_output(HEAT_PWM_PORT, HEAT_PWM_PIN, 0);
    pin_analog(LED_DIN_PORT, LED_DIN_PIN);
}
