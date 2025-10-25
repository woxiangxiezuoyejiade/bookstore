import { createApp } from 'vue'
import { createPinia } from 'pinia'

import PrimeVue from 'primevue/config';
import 'primeicons/primeicons.css'
import Aura from '@primeuix/themes/aura';
import Ripple from 'primevue/ripple';

import Menubar from 'primevue/menubar'
import Select from 'primevue/select'
import InputText from 'primevue/inputtext'
import Button from 'primevue/button'
import Badge from 'primevue/badge'
import Avatar from 'primevue/avatar'
import Menu from 'primevue/menu'
import Card from 'primevue/card'
import Tag from 'primevue/tag'
import ProgressSpinner from 'primevue/progressspinner'
import Message from 'primevue/message'
import Paginator from 'primevue/paginator'
import ToastService from 'primevue/toastservice';
import ConfirmDialog from 'primevue/confirmdialog'
import ConfirmationService from 'primevue/confirmationservice'
import Tooltip from 'primevue/tooltip';
import Carousel from 'primevue/carousel'
import InputNumber from 'primevue/inputnumber'
import Dialog from 'primevue/dialog'
import RadioButton from 'primevue/radiobutton'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(PrimeVue, {
    theme: {
        preset: Aura,
        options: {
            prefix: 'p',
            darkModeSelector: 'system',
            cssLayer: false
        }
    },
    ripple: true
 });
app.use(ToastService);
app.use(ConfirmationService);
app.component('ConfirmDialog', ConfirmDialog)
app.directive('tooltip', Tooltip);
app.directive('ripple', Ripple);

// 注册所有组件
app.component('Menubar', Menubar)
app.component('Select', Select)
app.component('InputText', InputText)
app.component('Button', Button)
app.component('Badge', Badge)
app.component('Avatar', Avatar)
app.component('Menu', Menu)
app.component('Card', Card)
app.component('Tag', Tag)
app.component('ProgressSpinner', ProgressSpinner)
app.component('Message', Message)
app.component('Paginator', Paginator)
app.component('Carousel', Carousel)
app.component('InputNumber', InputNumber)
app.component('Dialog', Dialog)
app.component('RadioButton', RadioButton)

app.mount('#app')
