const Bill = {
    data() {
        return {
            bill: [],
        };
    },

    computed: {
        calculateSubTotalBillPrice() {
            return this.bill.reduce((sum, item) => sum + (item.unitPrice * item.qty), 0);
        },

        calculateSSTCharge(){
            return this.calculateSubTotalBillPrice * 0.06;
        },

        calculateFinalPrice(){
            return this.calculateSubTotalBillPrice + this.calculateSSTCharge;
        },

    },

    methods: {
        payBill() {
            alert('Payment successful! Thank you for your purchase.');
            sessionStorage.removeItem('order'); // clear stored order
            this.$router.push("/"); // go back to home
        }
    },

    mounted() {
        // Retrieve packaged order data from sessionStorage
        const orderData = sessionStorage.getItem('order');
        if (orderData) {
            const parsed = JSON.parse(orderData);
            this.bill = parsed.items || [];
        } else {
            alert('No order data found. Redirecting to Home page.');
            this.$router.push("/");
        }
    },

    template: `
    <div class="my-3">

      <!-- Title -->
      <div class="text-center my-3">
        <h1 class="mb-3 brand-logo">Strawberry Secret</h1>
        <h5>Bill Summary</h5>
      </div>

      <div class="row justify-content-center">
        <div class="col-12 col-lg-10 col-xl-8">

          <!-- Table Header -->
          <div class="bg-white border border-warning border-3 rounded-5">
            <div class="row g-0 fw-semibold text-white border-bottom border-warning border-3 rounded-top-5">
              <div class="fs-5 fw-bold col-5 p-3 text-center">Product</div>
              <div class="fs-5 fw-bold col-2 p-3 text-center">Quantity</div>
              <div class="fs-5 fw-bold col-5 p-3 text-center">Subtotal</div>
            </div>

         
            <div v-for="(item, index) in bill" class="row g-0 align-items-center border-bottom">
                <div class="col-5 p-3">
                    <div class="d-flex align-items-center">
                    <img :src="item.image" class="rounded me-3" 
                        style="width: 100px; height: 100px; object-fit: cover;">
                        <div>
                            <h6 class="fw-semibold fs-5 mb-1">{{ item.name }}</h6>
                            <p class="text-muted fs-6 mb-1">Price: RM{{ item.unitPrice.toFixed(2) }}</p>
                        </div>
                    </div>
                </div>

                <!-- Quantity -->
                <div class="col-2 p-3 fs-5 text-center fw-semibold">{{ item.qty }}</div>

                <!-- Subtotal -->
                <div class="col-5 p-3 text-center fs-5">
                  <span>RM{{ (item.unitPrice * item.qty).toFixed(2) }}</span>
                </div>
              </div>
            </div>
        
          <!-- Checkout Summary -->
          <div class="bg-white rounded-5 shadow-sm mt-4 p-4">
            <div class="row justify-content-end">
              <div class="col-12 col-md-6 col-lg-4">
                  <div class="d-flex justify-content-between mb-2">
                    <span class="fs-5">Subtotal: </span>
                    <span class="fs-5 fw-semibold">RM{{ calculateSubTotalBillPrice.toFixed(2) }}</span>
                  </div>
                  <div class="d-flex justify-content-between mb-2">
                    <span class="fs-5">Delivery Fee (6%):</span>
                    <span class="fs-5 fw-semibold">RM{{ calculateSSTCharge.toFixed(2) }}</span>
                  </div>
                  <hr class="my-2">
                  <div class="d-flex justify-content-between mb-3">
                    <span class="fw-bold fs-3">Total:</span>
                    <span class="fw-bold fs-3 primary-color">
                        <span>RM</span>
                        <span name="total_amount">{{ calculateFinalPrice.toFixed(2) }}</span>
                    </span>
                  </div>

                <button class="btn-red w-100" @click="payBill">Pay Now</button>
              </div>
            </div>
          </div>
      </div>
    </div>
  </div>
    `

};