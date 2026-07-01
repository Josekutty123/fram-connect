from django.db import models


class Farmers(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(unique=True, max_length=191)
    password = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    place = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    join_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'farmers'

    def __str__(self):
        return self.email


class Admin(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    password = models.CharField(max_length=100)

    class Meta:
        db_table = 'admin'

    def __str__(self):
        return self.name


class Product(models.Model):
    id = models.AutoField(primary_key=True)
    farmer = models.ForeignKey(Farmers, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=20)
    category = models.CharField(max_length=100)
    quantity = models.IntegerField()
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product'

    def __str__(self):
        return self.name


class MarketStatus(models.Model):
    id = models.AutoField(primary_key=True)
    is_open = models.BooleanField(default=False)

    class Meta:
        db_table = 'market_status'

    def __str__(self):
        return 'Open' if self.is_open else 'Closed'


class Purchase(models.Model):
    id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    farmer = models.ForeignKey(Farmers, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20)
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    farmer_amount = models.DecimalField(max_digits=10, decimal_places=2)
    admin_amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchase_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'purchase'

    def __str__(self):
        return f"{self.customer_name} bought {self.quantity} {self.unit} of {self.product.name}"


class Message(models.Model):
    id = models.AutoField(primary_key=True)
    sender = models.ForeignKey(Farmers, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(Farmers, on_delete=models.CASCADE, related_name='received_messages')
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = 'message'

    def __str__(self):
        return f"Message from {self.sender.name} to {self.receiver.name}"


class Fertilizer(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    description = models.TextField()
    price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.IntegerField()
    unit = models.CharField(max_length=20, default='Kg')
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='fertilizers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'fertilizer'

    def __str__(self):
        return self.name


class FertilizerPurchase(models.Model):
    id = models.AutoField(primary_key=True)
    farmer = models.ForeignKey(Farmers, on_delete=models.CASCADE)
    fertilizer = models.ForeignKey(Fertilizer, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'fertilizer_purchase'

    def __str__(self):
        return f"{self.farmer.name} bought {self.quantity} of {self.fertilizer.name}"


class Seed(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.IntegerField()
    unit = models.CharField(max_length=20, default='Packet')
    seed_type = models.CharField(max_length=100)
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='seeds/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'seed'

    def __str__(self):
        return self.name


class SeedPurchase(models.Model):
    id = models.AutoField(primary_key=True)
    farmer = models.ForeignKey(Farmers, on_delete=models.CASCADE)
    seed = models.ForeignKey(Seed, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'seed_purchase'

    def __str__(self):
        return f"{self.farmer.name} bought {self.quantity} of {self.seed.name}"


class Plant(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.IntegerField()
    plant_category = models.CharField(max_length=100)
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='plants/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'plant'

    def __str__(self):
        return self.name


class PlantPurchase(models.Model):
    id = models.AutoField(primary_key=True)
    farmer = models.ForeignKey(Farmers, on_delete=models.CASCADE)
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'plant_purchase'

    def __str__(self):
        return f"{self.farmer.name} bought {self.quantity} of {self.plant.name}"


class FarmSupplyPurchase(models.Model):
    id = models.AutoField(primary_key=True)
    farmer = models.ForeignKey(Farmers, on_delete=models.CASCADE, null=True, blank=True)
    item_name = models.CharField(max_length=150)
    item_type = models.CharField(max_length=50)
    quantity = models.IntegerField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchase_date = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    class Meta:
        db_table = 'farm_supply_purchase'

    def __str__(self):
        farmer_name = self.farmer.name if self.farmer else "Unknown"
        return f"{farmer_name} bought {self.quantity} of {self.item_name}"