import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api'; // Adjust if your backend runs on a different port/host

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Function to set the authorization token for all subsequent requests
export const setAuthToken = (token) => {
  if (token) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  } else {
    delete apiClient.defaults.headers.common['Authorization'];
  }
};

// --- Authentication Endpoints ---

/**
 * Registers a new user.
 * @param {object} userData - User registration data (email, password, name, phone, address, role).
 * @returns {Promise<object>} - { access_token, token_type, user: { id, email, name, ... } }
 */
export const signup = async (userData) => {
  try {
    const response = await apiClient.post('/signup', userData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Logs in a user and returns an access token.
 * @param {object} credentials - User login credentials (email, password).
 * @returns {Promise<object>} - { access_token, token_type, user: { id, email, name, ... } }
 */
export const login = async (credentials) => {
  try {
    const response = await apiClient.post('/login', credentials);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Retrieves the profile of the current authenticated user.
 * @returns {Promise<object>} - User object { id, email, name, ... }
 */
export const getProfile = async () => {
  try {
    const response = await apiClient.get('/profile');
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Updates the profile of the current authenticated user.
 * @param {object} userData - User data to update (name, phone, address).
 * @returns {Promise<object>} - Updated User object { id, email, name, ... }
 */
export const updateProfile = async (userData) => {
  try {
    const response = await apiClient.put('/profile', userData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// --- Product Endpoints ---

/**
 * Retrieves a list of all products.
 * @param {number} [skip=0] - Number of items to skip.
 * @param {number} [limit=100] - Maximum number of items to return.
 * @returns {Promise<Array<object>>} - List of product objects.
 */
export const getProducts = async (skip = 0, limit = 100) => {
  try {
    const response = await apiClient.get(`/products?skip=${skip}&limit=${limit}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Retrieves a single product by its ID.
 * @param {number} productId - The ID of the product.
 * @returns {Promise<object>} - Product object.
 */
export const getProductById = async (productId) => {
  try {
    const response = await apiClient.get(`/products/${productId}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Creates a new product (Admin only).
 * @param {object} productData - Product creation data.
 * @returns {Promise<object>} - Created product object.
 */
export const createProduct = async (productData) => {
  try {
    const response = await apiClient.post('/products', productData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Updates an existing product by its ID (Admin only).
 * @param {number} productId - The ID of the product to update.
 * @param {object} productData - Product data to update.
 * @returns {Promise<object>} - Updated product object.
 */
export const updateProduct = async (productId, productData) => {
  try {
    const response = await apiClient.put(`/products/${productId}`, productData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Deletes a product by its ID (Admin only).
 * @param {number} productId - The ID of the product to delete.
 * @returns {Promise<void>} - No content on successful deletion.
 */
export const deleteProduct = async (productId) => {
  try {
    await apiClient.delete(`/products/${productId}`);
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// --- Category Endpoints ---

/**
 * Retrieves a list of all product categories.
 * @param {number} [skip=0] - Number of items to skip.
 * @param {number} [limit=100] - Maximum number of items to return.
 * @returns {Promise<Array<object>>} - List of category objects.
 */
export const getCategories = async (skip = 0, limit = 100) => {
  try {
    const response = await apiClient.get(`/categories?skip=${skip}&limit=${limit}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Creates a new product category (Admin only).
 * @param {object} categoryData - Category creation data.
 * @returns {Promise<object>} - Created category object.
 */
export const createCategory = async (categoryData) => {
  try {
    const response = await apiClient.post('/categories', categoryData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// --- Cart Endpoints ---

/**
 * Retrieves the current user's shopping cart.
 * @returns {Promise<Array<object>>} - List of cart item objects.
 */
export const getCart = async () => {
  try {
    const response = await apiClient.get('/cart');
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Adds a product to the current user's cart or updates its quantity.
 * @param {object} itemData - Cart item data (productId, quantity).
 * @returns {Promise<object>} - Added/updated cart item object.
 */
export const addItemToCart = async (itemData) => {
  try {
    const response = await apiClient.post('/cart', itemData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Updates the quantity of a specific product in the user's cart.
 * @param {number} productId - The ID of the product in the cart.
 * @param {object} itemData - New quantity data ({ quantity }).
 * @returns {Promise<object>} - Updated cart item object.
 */
export const updateCartItemQuantity = async (productId, itemData) => {
  try {
    const response = await apiClient.put(`/cart/${productId}`, itemData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Removes a product from the current user's cart.
 * @param {number} productId - The ID of the product to remove from the cart.
 * @returns {Promise<void>} - No content on successful deletion.
 */
export const removeItemFromCart = async (productId) => {
  try {
    await apiClient.delete(`/cart/${productId}`);
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// --- Order Endpoints ---

/**
 * Retrieves a list of all orders for the current user.
 * @returns {Promise<Array<object>>} - List of order objects.
 */
export const getOrders = async () => {
  try {
    const response = await apiClient.get('/orders');
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Retrieves a single order by its ID for the current user.
 * @param {number} orderId - The ID of the order.
 * @returns {Promise<object>} - Order object.
 */
export const getOrderById = async (orderId) => {
  try {
    const response = await apiClient.get(`/orders/${orderId}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Creates a new order from the current user's cart or provided items.
 * @param {object} orderData - Order creation data ({ items: [{ productId, quantity }] }).
 * @returns {Promise<object>} - Created order object.
 */
export const createOrder = async (orderData) => {
  try {
    const response = await apiClient.post('/orders', orderData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Updates an existing order by its ID (Admin only).
 * @param {number} orderId - The ID of the order to update.
 * @param {object} orderData - Order data to update (status, items).
 * @returns {Promise<object>} - Updated order object.
 */
export const updateOrder = async (orderId, orderData) => {
  try {
    const response = await apiClient.put(`/orders/${orderId}`, orderData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// --- Payment Endpoints ---

/**
 * Initiates a new payment for an order.
 * @param {object} paymentData - Payment details (order_id, amount, currency, payment_method).
 * @returns {Promise<object>} - Payment response object.
 */
export const createPayment = async (paymentData) => {
  try {
    const response = await apiClient.post('/payments', paymentData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Verifies a payment transaction and updates order status.
 * @param {object} verifyData - Verification details (payment_id, transaction_id).
 * @returns {Promise<object>} - Updated payment response object.
 */
export const verifyPayment = async (verifyData) => {
  try {
    const response = await apiClient.post('/payments/verify', verifyData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// --- Admin Endpoints ---

/**
 * Retrieves administrative statistics (Admin only).
 * @returns {Promise<object>} - Admin statistics object.
 */
export const getAdminStats = async () => {
  try {
    const response = await apiClient.get('/admin/stats');
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Seeds the database with initial data (Admin only).
 * @returns {Promise<object>} - Message response.
 */
export const seedDatabase = async () => {
  try {
    const response = await apiClient.post('/seed');
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

/**
 * Initializes demo data, including users, products, and orders (Admin only).
 * @returns {Promise<object>} - Message response.
 */
export const initDemo = async () => {
  try {
    const response = await apiClient.post('/init-demo');
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};
