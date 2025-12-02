const routes = [
  { path: "/", component: Home },
  { path: "/bill", component: Bill },
];

const router = VueRouter.createRouter({
  history: VueRouter.createWebHashHistory(),
  routes,
});

const app = Vue.createApp({

  setup() {
    const route = VueRouter.useRoute();
    return { route };
  },

  template: `
        <div id="app" class="container">
            <router-view></router-view>
        </div>
    `,
});

app.use(router).mount("#app");