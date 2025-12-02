const Home = {
      data() {
        return {
          discountActive: false,
          menuItems: [
            { name: "Chocolate Crepe Cake", price: 9.50, qty: 0, image: "images/chocolate_crepe_cake.jpg" },
            { name: "Cream Puffs", price: 6.00, qty: 0, image: "images/cream_puff.jpg" },
            { name: "Hot Chocolate", price: 10.00, qty: 0, image: "images/hot_chocolate.jpg" },
            { name: "Japanese Cheesecake", price: 15.50, qty: 0, image: "images/japanese_cheesecake.jpg" },
            { name: "Macarons", price: 2.00, qty: 0, image: "images/macarons.jpg" },
            { name: "Matcha Latte", price: 10.50, qty: 0, image: "images/matcha_latte.jpg" },
            { name: "Cloud Sundae", price: 5.00, qty: 0, image: "images/sundae.jpg" },
            { name: "Tiramisu Cup", price: 12.00, qty: 0, image: "images/tiramisu_cup.jpg" },
          ]
        }
      },

      methods: {
        calculateItemPrice(price) {
          if(this.discountActive){
            return price * 0.5;
          }
          return price;
        },
        
        packageOrder() {
          // Collect only ordered items
          const orderedItems = this.menuItems
            .filter(item => item.qty > 0)
            .map(item => ({
                name: item.name,
                qty: item.qty,
                unitPrice: this.calculateItemPrice(item.price),
                image: item.image,
            }));

          if (orderedItems.length === 0) {
            alert('Please add items before calculating the bill.');
            return;
          }
          
          // Package payload and store in sessionStorage
          const payload = {
            items: orderedItems,
          };

          sessionStorage.setItem('order', JSON.stringify(payload));
          this.$router.push("/bill");
        }
      },

      template: `
        <div>
          <!-- Header -->
          <div class="text-center my-3">
            <h1 class="mb-3 brand-logo">Strawberry Secret</h1>
            <h5>Billing System</h5>
          </div>

          <!-- Discount Toggle -->
          <div class="card shadow-lg mb-4 border-red">
            <div class="card-body">
              <div class="form-check form-switch d-flex align-items-center">
                <input class="form-check-input me-3 red-switch" type="checkbox" id="discountToggle"
                      v-model="discountActive" name="discount"
                      style="width: 50px; height: 25px; cursor: pointer;">
                <label class="form-check-label fs-5 fw-semibold" for="discountToggle" style="cursor: pointer;">
                  Late Evening Discount (50% OFF)
                </label>
              </div>
            </div>
          </div>

          <!-- Menu Items Grid -->
          <div class="row g-4 mb-4">
            <div class="col-md-6 col-lg-3" v-for="(item, index) in menuItems" :key="index">
              <div class="card menu-item shadow position-relative">
                <span class="discount-badge" v-if="discountActive">50% OFF</span>
                <img :src="item.image" class="menu-img" :alt="item.name">
                <div class="card-body">
                  <h6 class="fw-bold mb-2">{{ item.name }}</h6>
                  <div class="mb-2">
                    <span class="fs-5 fw-bold primary-color" v-if="!discountActive">RM{{ item.price.toFixed(2) }}</span>
                    <span class="original-price" v-if="discountActive">RM{{ item.price.toFixed(2) }}</span>
                    <span class="fs-5 fw-bold primary-color" v-if="discountActive">
                      RM{{ calculateItemPrice(item.price).toFixed(2) }}
                    </span>
                  </div>
                  <div class="input-group input-group-sm rounded-3">
                    <span class="input-group-text text-white">Quantity</span>
                    <input type="number" class="form-control qty-input" :name="'qty' + (index+1)"
                          min="0" max="99"
                          v-model.number="item.qty">
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Calculate Button -->
          <div class="text-center mb-4">
            <button @click="packageOrder" class="btn-red shadow-lg" name="submit_button">
              Calculate Bill
            </button>
          </div>
        </div>
      `
    };