<template>
  <div class="space-y-6 max-w-7xl mx-auto px-2 sm:px-4 pb-20">
    <!-- الرأس والتحكم السريع -->
    <div class="bg-white rounded-2xl p-5 border border-gray-100 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <Icon name="lucide:shield-check" class="w-7 h-7 text-emerald-600" />
          لوحة تحكم الإدارة الشاملة
        </h1>
        <p class="text-gray-500 text-sm mt-1">التحكم الكامل: التصنيفات، الإعلانات، المستخدمين، والبلاغات الرقابية</p>
      </div>
      <div class="flex items-center gap-2">
        <button
          @click="refreshCurrentTab"
          :disabled="loading"
          class="bg-emerald-50 hover:bg-emerald-100 text-emerald-700 px-4 py-2.5 rounded-xl text-xs font-semibold flex items-center gap-2 transition cursor-pointer"
        >
          <Icon name="lucide:refresh-cw" :class="{'animate-spin': loading}" class="w-4 h-4 text-emerald-600" />
          تحديث البيانات
        </button>
      </div>
    </div>

    <!-- شريط التبويبات -->
    <div class="flex items-center gap-2 border-b border-gray-200 pb-3 overflow-x-auto no-scrollbar">
      <button
        @click="activeTab = 'overview'"
        :class="activeTab === 'overview' ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20' : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'"
        class="px-4 py-2.5 rounded-xl text-sm font-semibold flex items-center gap-2 whitespace-nowrap transition cursor-pointer"
      >
        <Icon name="lucide:layout-dashboard" class="w-4 h-4" />
        <span>النظرة العامة</span>
      </button>

      <button
        @click="switchTab('categories')"
        :class="activeTab === 'categories' ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20' : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'"
        class="px-4 py-2.5 rounded-xl text-sm font-semibold flex items-center gap-2 whitespace-nowrap transition cursor-pointer"
      >
        <Icon name="lucide:tags" class="w-4 h-4" />
        <span>إدارة التصنيفات</span>
        <span :class="activeTab === 'categories' ? 'bg-emerald-700 text-white' : 'bg-gray-100 text-gray-600'" class="text-xs px-2 py-0.5 rounded-full font-bold">
          {{ categories.length }}
        </span>
      </button>

      <button
        @click="switchTab('listings')"
        :class="activeTab === 'listings' ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20' : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'"
        class="px-4 py-2.5 rounded-xl text-sm font-semibold flex items-center gap-2 whitespace-nowrap transition cursor-pointer"
      >
        <Icon name="lucide:shopping-bag" class="w-4 h-4" />
        <span>إدارة الإعلانات</span>
        <span :class="activeTab === 'listings' ? 'bg-emerald-700 text-white' : 'bg-gray-100 text-gray-600'" class="text-xs px-2 py-0.5 rounded-full font-bold">
          {{ stats.total_listings }}
        </span>
      </button>

      <button
        @click="switchTab('users')"
        :class="activeTab === 'users' ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20' : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'"
        class="px-4 py-2.5 rounded-xl text-sm font-semibold flex items-center gap-2 whitespace-nowrap transition cursor-pointer"
      >
        <Icon name="lucide:users" class="w-4 h-4" />
        <span>إدارة المستخدمين</span>
        <span :class="activeTab === 'users' ? 'bg-emerald-700 text-white' : 'bg-gray-100 text-gray-600'" class="text-xs px-2 py-0.5 rounded-full font-bold">
          {{ stats.total_users }}
        </span>
      </button>

      <button
        @click="switchTab('reports')"
        :class="activeTab === 'reports' ? 'bg-red-600 text-white shadow-md shadow-red-600/20' : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'"
        class="px-4 py-2.5 rounded-xl text-sm font-semibold flex items-center gap-2 whitespace-nowrap transition cursor-pointer"
      >
        <Icon name="lucide:shield-alert" class="w-4 h-4" :class="activeTab === 'reports' ? 'text-white' : 'text-red-500'" />
        <span>البلاغات والرقابة</span>
        <span v-if="pendingReportsCount > 0" class="bg-red-500 text-white text-xs px-2 py-0.5 rounded-full font-bold">
          {{ pendingReportsCount }}
        </span>
      </button>
    </div>

    <!-- تنبيهات العمليات -->
    <div v-if="alertMessage" :class="alertType === 'error' ? 'bg-red-50 border-red-200 text-red-700' : 'bg-emerald-50 border-emerald-200 text-emerald-800'" class="p-4 rounded-xl border flex items-center justify-between text-sm shadow-sm transition">
      <div class="flex items-center gap-2.5">
        <Icon :name="alertType === 'error' ? 'lucide:alert-circle' : 'lucide:check-circle-2'" class="w-5 h-5 flex-shrink-0" />
        <span class="font-medium">{{ alertMessage }}</span>
      </div>
      <button @click="alertMessage = ''" class="text-gray-400 hover:text-gray-700 text-base cursor-pointer">✕</button>
    </div>

    <!-- 1. نظرة عامة -->
    <div v-if="activeTab === 'overview'" class="space-y-6">
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="bg-white border border-gray-100 shadow-sm p-5 rounded-2xl">
          <div class="flex items-center justify-between">
            <span class="text-gray-600 text-sm font-medium">إجمالي المستخدمين</span>
            <div class="w-11 h-11 rounded-xl bg-blue-50 flex items-center justify-center text-blue-600">
              <Icon name="lucide:users" class="w-6 h-6" />
            </div>
          </div>
          <div class="text-3xl font-extrabold text-gray-900 mt-3">{{ stats.total_users }}</div>
          <div class="text-emerald-600 text-xs mt-2 font-medium flex items-center gap-1">
            <Icon name="lucide:check" class="w-3.5 h-3.5" /> حسابات مسجلة
          </div>
        </div>

        <div class="bg-white border border-gray-100 shadow-sm p-5 rounded-2xl">
          <div class="flex items-center justify-between">
            <span class="text-gray-600 text-sm font-medium">الإعلانات النشطة</span>
            <div class="w-11 h-11 rounded-xl bg-emerald-50 flex items-center justify-center text-emerald-600">
              <Icon name="lucide:shopping-bag" class="w-6 h-6" />
            </div>
          </div>
          <div class="text-3xl font-extrabold text-gray-900 mt-3">{{ stats.total_listings }}</div>
          <div class="text-emerald-600 text-xs mt-2 font-medium flex items-center gap-1">
            <Icon name="lucide:check" class="w-3.5 h-3.5" /> معروضة في السوق
          </div>
        </div>

        <div class="bg-white border border-gray-100 shadow-sm p-5 rounded-2xl">
          <div class="flex items-center justify-between">
            <span class="text-gray-600 text-sm font-medium">الرسائل والمحادثات</span>
            <div class="w-11 h-11 rounded-xl bg-purple-50 flex items-center justify-center text-purple-600">
              <Icon name="lucide:message-square" class="w-6 h-6" />
            </div>
          </div>
          <div class="text-3xl font-extrabold text-gray-900 mt-3">{{ stats.total_messages }}</div>
          <div class="text-purple-600 text-xs mt-2 font-medium flex items-center gap-1">
            <Icon name="lucide:activity" class="w-3.5 h-3.5" /> تفاعل المشتري والبائع
          </div>
        </div>

        <div class="bg-white border border-gray-100 shadow-sm p-5 rounded-2xl">
          <div class="flex items-center justify-between">
            <span class="text-gray-600 text-sm font-medium">البلاغات المعلقة</span>
            <div class="w-11 h-11 rounded-xl bg-red-50 flex items-center justify-center text-red-600">
              <Icon name="lucide:shield-alert" class="w-6 h-6" />
            </div>
          </div>
          <div class="text-3xl font-extrabold text-gray-900 mt-3">{{ pendingReportsCount }}</div>
          <div class="text-red-600 text-xs mt-2 font-medium flex items-center gap-1">
            <Icon name="lucide:alert-circle" class="w-3.5 h-3.5" /> تحتاج مراجعة الإدارة
          </div>
        </div>
      </div>
    </div>

    <!-- 2. إدارة التصنيفات -->
    <div v-else-if="activeTab === 'categories'" class="space-y-6">
      <div class="bg-white border border-gray-100 shadow-sm p-5 rounded-2xl">
        <h3 class="text-base font-bold text-gray-900 mb-4 flex items-center gap-2">
          <Icon name="lucide:plus-circle" class="w-5 h-5 text-emerald-600" />
          إضافة تصنيف جديد
        </h3>
        <form @submit.prevent="createCategory" class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">اسم القسم</label>
            <input v-model="newCat.name" type="text" placeholder="مثال: أثاث وديكور" required class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-2.5 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">شكل الأيقونة</label>
            <select v-model="newCat.icon" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-3 py-2.5 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white cursor-pointer">
              <option value="lucide:tag">أيقونة موحدة (وسم عام)</option>
              <option value="lucide:smartphone">هواتف وذكاء اصطناعي</option>
              <option value="lucide:laptop">كمبيوتر ولابتوب</option>
              <option value="lucide:car">سيارات ومركبات</option>
              <option value="lucide:home">عقارات ومنازل</option>
              <option value="lucide:armchair">أثاث وديكور</option>
              <option value="lucide:shirt">ملابس وموضة</option>
              <option value="lucide:baby">مستلزمات أطفال</option>
              <option value="lucide:briefcase">وظائف وأعمال</option>
              <option value="lucide:wrench">خدمات وصيانة</option>
              <option value="lucide:bike">رياضة وهوايات</option>
            </select>
          </div>
          <div class="flex items-end">
            <button type="submit" :disabled="actionLoading" class="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-semibold py-2.5 rounded-xl text-sm transition flex items-center justify-center gap-2 cursor-pointer shadow-sm">
              <Icon v-if="actionLoading" name="lucide:loader" class="animate-spin w-4 h-4" />
              <span>إضافة القسم الآن</span>
            </button>
          </div>
        </form>
      </div>

      <div class="bg-white border border-gray-100 shadow-sm rounded-2xl overflow-hidden">
        <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <h3 class="font-bold text-gray-900 text-sm">الأقسام الحالية ({{ categories.length }})</h3>
          <button @click="fetchCategories" class="text-xs text-emerald-600 hover:text-emerald-700 font-semibold flex items-center gap-1 cursor-pointer">
            <Icon name="lucide:refresh-cw" class="w-3.5 h-3.5" /> تحديث
          </button>
        </div>
        <div class="divide-y divide-gray-100">
          <div v-for="cat in categories" :key="cat.id" class="p-4 flex items-center justify-between hover:bg-gray-50 transition">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-xl bg-emerald-50 flex items-center justify-center text-emerald-600">
                <Icon :name="(cat.icon && cat.icon.trim()) ? cat.icon : 'lucide:tag'" class="w-5 h-5" />
              </div>
              <div>
                <div class="font-bold text-gray-900 text-sm">{{ cat.name }}</div>
                <div class="text-xs text-gray-400">الاسم اللطيف: {{ cat.slug }}</div>
              </div>
            </div>
            <button @click="deleteCategory(cat.id)" :disabled="actionLoading" class="text-red-500 hover:text-red-700 p-2 rounded-lg hover:bg-red-50 transition cursor-pointer">
              <Icon name="lucide:trash-2" class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 3. إدارة الإعلانات -->
    <div v-else-if="activeTab === 'listings'" class="space-y-4">
      <div class="bg-white border border-gray-100 shadow-sm rounded-2xl overflow-hidden">
        <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <div class="flex items-center gap-3">
            <h3 class="font-bold text-gray-900 text-sm">جميع الإعلانات ({{ listings.length }})</h3>
            <NuxtLink to="/sell" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-3 py-1.5 rounded-lg flex items-center gap-1.5 font-semibold transition">
              <Icon name="lucide:plus-circle" class="w-3.5 h-3.5" /> نشر إعلان جديد
            </NuxtLink>
          </div>
          <button @click="fetchListings" class="text-xs text-emerald-600 hover:text-emerald-700 font-semibold flex items-center gap-1 cursor-pointer">
            <Icon name="lucide:refresh-cw" class="w-3.5 h-3.5" /> تحديث
          </button>
        </div>

        <div v-if="listings.length === 0" class="p-8 text-center text-gray-400 text-sm">
          لا توجد إعلانات مسجلة
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-right text-sm">
            <thead class="bg-gray-50 text-gray-700 text-xs border-b border-gray-100">
              <tr>
                <th class="p-4 font-bold">الإعلان</th>
                <th class="p-4 font-bold">القسم</th>
                <th class="p-4 font-bold">السعر</th>
                <th class="p-4 font-bold">البائع</th>
                <th class="p-4 font-bold">الحالة الحالية</th>
                <th class="p-4 font-bold text-center">تغيير الحالة</th>
                <th class="p-4 font-bold text-center">حذف</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 text-gray-700">
              <tr v-for="item in listings" :key="item.id" class="hover:bg-gray-50/60 transition">
                <td class="p-4 font-semibold text-gray-900 max-w-[200px] truncate">
                  <NuxtLink :to="`/listing/${item.slug || item.id}`" target="_blank" class="hover:text-emerald-600 flex items-center gap-1">
                    <span>{{ item.title }}</span>
                    <Icon name="lucide:external-link" class="w-3 h-3 text-gray-400 shrink-0" />
                  </NuxtLink>
                </td>
                <td class="p-4 text-gray-600">{{ item.category?.name || item.category || 'عام' }}</td>
                <td class="p-4 font-bold text-emerald-600">{{ item.price }} ج.م</td>
                <td class="p-4 text-gray-600">{{ item.user?.username || item.seller?.name || 'مستخدم' }}</td>
                <td class="p-4">
                  <span
                    :class="{
                      'bg-emerald-50 text-emerald-700 border-emerald-200': item.status === 'available',
                      'bg-blue-50 text-blue-700 border-blue-200': item.status === 'sold',
                      'bg-yellow-50 text-yellow-700 border-yellow-200': item.status === 'pending',
                      'bg-gray-100 text-gray-700 border-gray-200': item.status === 'archived'
                    }"
                    class="px-2.5 py-1 rounded-full text-xs font-bold border inline-block"
                  >
                    {{ item.status === 'available' ? 'متاح' : (item.status === 'sold' ? 'مباع' : (item.status === 'pending' ? 'معلق' : 'مؤرشف')) }}
                  </span>
                </td>
                <td class="p-4 text-center">
                  <select
                    :value="item.status"
                    @change="updateListingStatus(item, ($event.target as HTMLSelectElement).value)"
                    class="bg-gray-50 border border-gray-200 text-gray-800 text-xs rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-emerald-500 font-medium cursor-pointer"
                  >
                    <option value="available">متاح (Available)</option>
                    <option value="sold">تم البيع (Sold)</option>
                    <option value="pending">قيد المراجعة (Pending)</option>
                    <option value="archived">مؤرشف (Archived)</option>
                  </select>
                </td>
                <td class="p-4 text-center">
                  <button @click="deleteListing(item.id)" title="حذف الإعلان" class="p-2 text-red-500 hover:text-red-700 hover:bg-red-50 rounded-lg transition cursor-pointer">
                    <Icon name="lucide:trash-2" class="w-4 h-4" />
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 4. إدارة المستخدمين -->
    <div v-else-if="activeTab === 'users'" class="space-y-6">
      <div class="bg-white border border-gray-100 shadow-sm p-5 rounded-2xl">
        <h3 class="text-base font-bold text-gray-900 mb-4 flex items-center gap-2">
          <Icon name="lucide:user-plus" class="w-5 h-5 text-emerald-600" />
          إضافة حساب مستخدم / عميل جديد
        </h3>
        <form @submit.prevent="createUser" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">اسم المستخدم (Username) *</label>
            <input v-model="newUser.username" type="text" required placeholder="مثال: ahmed_ali" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-2 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">الاسم الكامل</label>
            <input v-model="newUser.first_name" type="text" placeholder="مثال: أحمد علي" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-2 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">البريد الإلكتروني</label>
            <input v-model="newUser.email" type="email" placeholder="user@example.com" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-2 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">رقم الهاتف</label>
            <input v-model="newUser.phone" type="text" placeholder="010xxxxxxxx" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-2 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-gray-700 mb-1">كلمة المرور *</label>
            <input v-model="newUser.password" type="password" required placeholder="••••••••" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-2 text-sm text-gray-900 focus:outline-none focus:border-emerald-500 focus:bg-white" />
          </div>
          <div class="flex items-center gap-3 pt-5">
            <label class="flex items-center gap-2 cursor-pointer text-xs font-semibold text-gray-700">
              <input v-model="newUser.is_staff" type="checkbox" class="w-4 h-4 text-emerald-600 rounded border-gray-300 focus:ring-emerald-500" />
              <span>منح صلاحية مشرف (Staff)</span>
            </label>
          </div>
          <div class="lg:col-span-3 flex justify-end">
            <button type="submit" :disabled="actionLoading" class="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold px-6 py-2.5 rounded-xl text-sm transition flex items-center gap-2 cursor-pointer shadow-sm">
              <Icon v-if="actionLoading" name="lucide:loader" class="animate-spin w-4 h-4" />
              <span>إنشاء الحساب الآن</span>
            </button>
          </div>
        </form>
      </div>

      <div class="bg-white border border-gray-100 shadow-sm rounded-2xl overflow-hidden">
        <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <h3 class="font-bold text-gray-900 text-sm">حسابات المنصة المسجلة ({{ users.length }})</h3>
          <button @click="fetchUsers" class="text-xs text-emerald-600 hover:text-emerald-700 font-semibold flex items-center gap-1 cursor-pointer">
            <Icon name="lucide:refresh-cw" class="w-3.5 h-3.5" /> تحديث
          </button>
        </div>

        <div v-if="users.length === 0" class="p-8 text-center text-gray-400 text-sm">
          جاري تحميل بيانات الأعضاء...
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-right text-sm">
            <thead class="bg-gray-50 text-gray-700 text-xs border-b border-gray-100">
              <tr>
                <th class="p-4 font-bold">اسم الحساب</th>
                <th class="p-4 font-bold">الاسم الكامل</th>
                <th class="p-4 font-bold">البريد الإلكتروني</th>
                <th class="p-4 font-bold">الهاتف</th>
                <th class="p-4 font-bold">الإعلانات</th>
                <th class="p-4 font-bold">الرتبة</th>
                <th class="p-4 font-bold">الحالة</th>
                <th class="p-4 font-bold text-center">الإجراء</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 text-gray-700">
              <tr v-for="u in users" :key="u.id" class="hover:bg-gray-50/60 transition">
                <td class="p-4 font-bold text-gray-900">{{ u.username }}</td>
                <td class="p-4 text-gray-600">{{ u.name || '—' }}</td>
                <td class="p-4 text-gray-500 font-mono text-xs">{{ u.email || '—' }}</td>
                <td class="p-4 font-mono text-xs">{{ u.phone || '—' }}</td>
                <td class="p-4 font-bold text-emerald-600">{{ u.listings_count ?? 0 }}</td>
                <td class="p-4">
                  <span v-if="u.is_superuser || u.is_staff" class="bg-purple-50 text-purple-700 border border-purple-200 px-2.5 py-0.5 rounded-md text-xs font-bold">
                    مشرف (Staff)
                  </span>
                  <span v-else class="bg-gray-100 text-gray-600 px-2.5 py-0.5 rounded-md text-xs font-medium">
                    عضو
                  </span>
                </td>
                <td class="p-4">
                  <span
                    :class="u.is_active ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-red-50 text-red-700 border-red-200'"
                    class="px-2.5 py-0.5 rounded-full text-xs font-bold border"
                  >
                    {{ u.is_active ? 'نشط' : 'محظور' }}
                  </span>
                </td>
                <td class="p-4 text-center">
                  <button
                    @click="toggleUserStatus(u)"
                    :disabled="u.is_superuser"
                    :class="u.is_active ? 'bg-red-50 hover:bg-red-100 text-red-700 border-red-200' : 'bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border-emerald-200'"
                    class="text-xs font-semibold px-3 py-1.5 rounded-lg border transition cursor-pointer disabled:opacity-30 disabled:cursor-not-allowed"
                  >
                    {{ u.is_superuser ? 'حساب رئيسي' : (u.is_active ? 'حظر الحساب' : 'تنشيط الحساب') }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 5. إدارة البلاغات والرقابة -->
    <div v-else-if="activeTab === 'reports'" class="space-y-4">
      <div class="bg-white border border-gray-100 shadow-sm rounded-2xl overflow-hidden">
        <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <div class="flex items-center gap-2">
            <Icon name="lucide:shield-alert" class="w-5 h-5 text-red-600" />
            <h3 class="font-bold text-gray-900 text-sm">بلاغات الإعلانات المخالفة ({{ reports.length }})</h3>
          </div>
          <button @click="fetchReports" class="text-xs text-emerald-600 hover:text-emerald-700 font-semibold flex items-center gap-1 cursor-pointer">
            <Icon name="lucide:refresh-cw" class="w-3.5 h-3.5" /> تحديث
          </button>
        </div>

        <div v-if="reports.length === 0" class="p-8 text-center text-gray-400 text-sm">
          لا توجد بلاغات مسجلة حالياً، السوق آمن تماماً!
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-right text-sm">
            <thead class="bg-gray-50 text-gray-700 text-xs border-b border-gray-100">
              <tr>
                <th class="p-4 font-bold">الإعلان المخالف</th>
                <th class="p-4 font-bold">صاحب الإعلان</th>
                <th class="p-4 font-bold">المُبلّغ</th>
                <th class="p-4 font-bold">سبب المخالفة</th>
                <th class="p-4 font-bold">التفاصيل</th>
                <th class="p-4 font-bold">الحالة</th>
                <th class="p-4 font-bold text-center">إجراءات المشرف</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 text-gray-700">
              <tr v-for="rep in reports" :key="rep.id" class="hover:bg-gray-50/60 transition">
                <td class="p-4 font-bold text-gray-900 max-w-[180px] truncate">
                  <NuxtLink v-if="rep.listing_id" :to="'/listing/' + (rep.listing_slug || rep.listing_id)" target="_blank" class="hover:text-emerald-600 flex items-center gap-1">
                    <span>{{ rep.listing_title }}</span>
                    <Icon name="lucide:external-link" class="w-3 h-3 text-gray-400 shrink-0" />
                  </NuxtLink>
                  <span v-else class="text-gray-400 italic">محذوف</span>
                </td>
                <td class="p-4 font-medium text-gray-800">{{ rep.seller_name }}</td>
                <td class="p-4 text-gray-600 text-xs">{{ rep.reporter_name }}</td>
                <td class="p-4">
                  <span class="px-2 py-0.5 rounded text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200">
                    {{ rep.reason_label }}
                  </span>
                </td>
                <td class="p-4 text-xs text-gray-600 max-w-[200px] truncate" :title="rep.details">
                  {{ rep.details || 'بدون تفاصيل إضافية' }}
                </td>
                <td class="p-4">
                  <span
                    :class="{
                      'bg-red-50 text-red-700 border-red-200': rep.status === 'pending',
                      'bg-emerald-50 text-emerald-700 border-emerald-200': rep.status === 'resolved',
                      'bg-gray-100 text-gray-600 border-gray-200': rep.status === 'dismissed'
                    }"
                    class="px-2 py-0.5 rounded-full text-xs font-bold border inline-block"
                  >
                    {{ rep.status === 'pending' ? 'قيد المراجعة' : (rep.status === 'resolved' ? 'تم اتخاذ إجراء' : 'تم التجاهل') }}
                  </span>
                </td>
                <td class="p-4 text-center">
                  <div v-if="rep.status === 'pending'" class="flex items-center justify-center gap-1.5">
                    <button
                      @click="takeReportAction(rep.id, 'ban_user')"
                      title="حظر البائع وحذف الإعلان"
                      class="px-2.5 py-1 text-xs font-bold bg-red-600 hover:bg-red-700 text-white rounded-lg transition shadow-xs cursor-pointer flex items-center gap-1"
                    >
                      <Icon name="lucide:user-x" class="w-3.5 h-3.5" />
                      حظر وحذف
                    </button>
                    <button
                      @click="takeReportAction(rep.id, 'delete_listing')"
                      title="حذف الإعلان فقط"
                      class="px-2 py-1 text-xs font-semibold bg-amber-50 hover:bg-amber-100 text-amber-700 border border-amber-200 rounded-lg transition cursor-pointer"
                    >
                      حذف الإعلان
                    </button>
                    <button
                      @click="dismissReport(rep.id)"
                      title="تجاهل البلاغ"
                      class="px-2 py-1 text-xs font-semibold bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition cursor-pointer"
                    >
                      تجاهل
                    </button>
                  </div>
                  <span v-else class="text-xs text-gray-400">مكتمل</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  middleware: ['admin'],
  layout: 'default'
})

useHead({ title: 'لوحة التحكم - الإدارة الشاملة' })

const api = useApi()

const activeTab = ref<'overview' | 'categories' | 'listings' | 'users' | 'reports'>('overview')
const loading = ref(false)
const actionLoading = ref(false)
const alertMessage = ref('')
const alertType = ref<'success' | 'error'>('success')

const stats = ref({
  total_users: 0,
  total_listings: 0,
  total_messages: 0,
  pending_reports: 0
})

const categories = ref<any[]>([])
const listings = ref<any[]>([])
const users = ref<any[]>([])
const reports = ref<any[]>([])

const newCat = ref({
  name: '',
  icon: 'lucide:tag'
})

const newUser = ref({
  username: '',
  first_name: '',
  email: '',
  phone: '',
  password: '',
  is_staff: false
})

const pendingReportsCount = computed(() => reports.value.filter(r => r.status === 'pending').length)

function showAlert(msg: string, type: 'success' | 'error' = 'success') {
  alertMessage.value = msg
  alertType.value = type
  setTimeout(() => {
    alertMessage.value = ''
  }, 4000)
}

function switchTab(tab: 'overview' | 'categories' | 'listings' | 'users' | 'reports') {
  activeTab.value = tab
  if (tab === 'categories' && categories.value.length === 0) fetchCategories()
  if (tab === 'listings' && listings.value.length === 0) fetchListings()
  if (tab === 'users' && users.value.length === 0) fetchUsers()
  if (tab === 'reports') fetchReports()
}

function refreshCurrentTab() {
  if (activeTab.value === 'overview') fetchStats()
  else if (activeTab.value === 'categories') fetchCategories()
  else if (activeTab.value === 'listings') fetchListings()
  else if (activeTab.value === 'users') fetchUsers()
  else if (activeTab.value === 'reports') fetchReports()
}

// 1. الإحصائيات
async function fetchStats() {
  loading.value = true
  try {
    const res: any = await api('/admin/stats/')
    if (res.success && res.data) {
      stats.value = res.data
    } else if (res.total_users !== undefined) {
      stats.value = res
    }
  } catch (err) {
    showAlert('تعذر جلب الإحصائيات المحدثة', 'error')
  } finally {
    loading.value = false
  }
}

// 2. التصنيفات
async function fetchCategories() {
  loading.value = true
  try {
    const res: any = await api('/categories/')
    categories.value = Array.isArray(res) ? res : (res.data || [])
  } catch (err) {
    showAlert('تعذر جلب الأقسام', 'error')
  } finally {
    loading.value = false
  }
}

async function createCategory() {
  actionLoading.value = true
  try {
    const res: any = await api('/admin/categories/create/', {
      method: 'POST',
      body: newCat.value
    })
    if (res.success) {
      showAlert('تمت إضافة القسم بنجاح')
      newCat.value.name = ''
      await fetchCategories()
    }
  } catch (err) {
    showAlert('حدث خطأ أثناء إضافة القسم', 'error')
  } finally {
    actionLoading.value = false
  }
}

async function deleteCategory(id: number) {
  if (!confirm('هل أنت متأكد من حذف هذا التصنيف؟')) return
  actionLoading.value = true
  try {
    const res: any = await api(`/admin/categories/${id}/delete/`, {
      method: 'DELETE'
    })
    if (res.success) {
      showAlert('تم حذف القسم بنجاح')
      await fetchCategories()
    }
  } catch (err) {
    showAlert('تعذر حذف القسم', 'error')
  } finally {
    actionLoading.value = false
  }
}

// 3. الإعلانات
async function fetchListings() {
  loading.value = true
  try {
    const res: any = await api('/admin/listings/')
    listings.value = Array.isArray(res) ? res : (res.data || res.results || [])
  } catch (err) {
    showAlert('تعذر جلب قائمة الإعلانات', 'error')
  } finally {
    loading.value = false
  }
}

async function updateListingStatus(item: any, newStatus: string) {
  try {
    const res: any = await api(`/admin/listings/${item.id}/status/`, {
      method: 'POST',
      body: { status: newStatus }
    })
    if (res.success) {
      item.status = newStatus
      showAlert('تم تحديث حالة الإعلان بنجاح')
    }
  } catch {
    showAlert('تعذر تغيير حالة الإعلان', 'error')
  }
}

async function deleteListing(id: number) {
  if (!confirm('هل أنت متأكد من حذف هذا الإعلان نهائياً من قاعدة البيانات؟')) return
  try {
    const res: any = await api(`/admin/listings/${id}/delete/`, { method: 'DELETE' })
    if (res.success) {
      listings.value = listings.value.filter(l => l.id !== id)
      showAlert('تم حذف الإعلان نهائياً')
      fetchStats()
    }
  } catch {
    showAlert('تعذر حذف الإعلان', 'error')
  }
}

// 4. المستخدمين
async function fetchUsers() {
  loading.value = true
  try {
    const res: any = await api('/admin/users/')
    users.value = Array.isArray(res) ? res : (res.data || res.results || [])
  } catch (err) {
    showAlert('تعذر تحميل بيانات المستخدمين', 'error')
  } finally {
    loading.value = false
  }
}

async function createUser() {
  actionLoading.value = true
  try {
    const res: any = await api('/admin/users/create/', {
      method: 'POST',
      body: newUser.value
    })
    if (res.success) {
      showAlert('تم إنشاء الحساب بنجاح')
      newUser.value = {
        username: '',
        first_name: '',
        email: '',
        phone: '',
        password: '',
        is_staff: false
      }
      await fetchUsers()
      await fetchStats()
    } else {
      showAlert(res.message || 'حدث خطأ أثناء إنشاء الحساب', 'error')
    }
  } catch (err: any) {
    showAlert(err?.data?.message || 'تعذر إنشاء الحساب', 'error')
  } finally {
    actionLoading.value = false
  }
}

async function toggleUserStatus(u: any) {
  try {
    const res: any = await api(`/admin/users/${u.id}/toggle-status/`, {
      method: 'PATCH'
    })
    if (res.success) {
      u.is_active = res.is_active
      showAlert(res.message || 'تم تحديث حالة الحساب بنجاح')
    } else {
      showAlert(res.message || 'تعذر تغيير حالة الحساب', 'error')
    }
  } catch (err: any) {
    showAlert(err?.data?.message || 'تعذر تغيير حالة الحساب', 'error')
  }
}

// 5. البلاغات والرقابة
async function fetchReports() {
  loading.value = true
  try {
    const res: any = await api('/admin/reports/')
    reports.value = res.data || []
  } catch {
    showAlert('تعذر تحميل البلاغات', 'error')
  } finally {
    loading.value = false
  }
}

async function dismissReport(id: number) {
  try {
    const res: any = await api(`/admin/reports/${id}/dismiss/`, { method: 'POST' })
    if (res.success) {
      showAlert('تم تجاهل البلاغ بنجاح')
      await fetchReports()
    }
  } catch {
    showAlert('تعذر تجاهل البلاغ', 'error')
  }
}

async function takeReportAction(id: number, actionType: 'delete_listing' | 'ban_user') {
  const confirmMsg = actionType === 'ban_user'
    ? 'هل أنت متأكد من حظر هذا البائع نهائياً وحذف إعلانه المخالف؟'
    : 'هل أنت متأكد من حذف هذا الإعلان المخالف؟'

  if (!confirm(confirmMsg)) return

  try {
    const res: any = await api(`/admin/reports/${id}/action/`, {
      method: 'POST',
      body: { action: actionType }
    })
    if (res.success) {
      showAlert(res.message || 'تم اتخاذ الإجراء بنجاح')
      await fetchReports()
      await fetchStats()
    }
  } catch {
    showAlert('تعذر اتخاذ الإجراء', 'error')
  }
}

onMounted(() => {
  fetchStats()
  fetchCategories()
  fetchReports()
})
</script>

<style scoped>
.no-scrollbar::-webkit-scrollbar {
  display: none;
}
.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>
