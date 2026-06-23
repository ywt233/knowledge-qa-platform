import { createI18n } from 'vue-i18n'
import zhCn from './locales/zh-CN'

const i18n = createI18n({
  legacy: false,
  locale: 'zh-CN',
  fallbackLocale: 'zh-CN',
  messages: {
    'zh-CN': zhCn,
  },
})

export default i18n
