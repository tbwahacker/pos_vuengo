from django.shortcuts import render
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.status import HTTP_500_INTERNAL_SERVER_ERROR, HTTP_200_OK, HTTP_201_CREATED
from rest_framework.authentication import authenticate
from django.db import transaction
from django.contrib.auth.models import User, Group
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from .models import Products
from myapp.serializers import UserSerializer, ProductsSerializer

# Create your views here.
def get_token(user):
    refresh = RefreshToken.for_user(user=user)
    access = refresh.access_token
    return {
        'access': str(access),
        'refresh': str(refresh)
    }

class LoginView(APIView):
    def post(self, request):
        try:
            data  = request.data
            username = data.get('username')
            password = data.get('password')
            user = authenticate(request=request, username=username, password=password)
            if user:
                user_data = UserSerializer(user).data
                return Response({'user':user_data, 'tokens':get_token(user)}, status=HTTP_200_OK)
            return Response({'error':'Invalid credentials'})  
        except Exception as e:
            return Response({'error':str(e)}, status=HTTP_500_INTERNAL_SERVER_ERROR)    

class RegisterView(APIView):
    def post(self, request):
        try:
            with transaction.atomic(): # Ensure rollback when one insertion fails or any failure
                data  = request.data
                username = data.get('username')
                password = data.get('password')
                role = data.get('role')

                if not username and not password:
                    return Response({'error':'username and passwords required'})
                
                if User.objects.filter(username=username).exists():
                    return Response({'error':'User already exists'})

                if not role:
                    return Response({'error':'Role is required'})
                
                if role == 'admin': # By default django has an admin role, so ne nedd to duplicate
                    user = User.objects.create_user(username=username, password=password, is_staff=True)
                    user.is_superuser = True # Give them all permissions
                    user.save()
                    if user:
                        user_data = UserSerializer(user).data
                        return Response({'user':user_data, 'tokens':get_token(user)}, status=HTTP_201_CREATED)
                else:
                    user = User.objects.create_user(username=username, password=password)
                    if user:
                        group, _ = Group.objects.get_or_create(name=role)
                        user.groups.add(group)
                        user_data = UserSerializer(user).data
                        return Response({'user':user_data, 'tokens':get_token(user)}, status=HTTP_201_CREATED)
                
                return Response({'error':'Invalid credentials'})  
        except Exception as e:
            return Response({'error':str(e)}, status=HTTP_500_INTERNAL_SERVER_ERROR)            

class LogoutView(APIView):
    def post(self, request):
        try:        
            old_refresh = request.data.get('refresh')
            refresh = RefreshToken(old_refresh)
            refresh.blacklist
            return Response({'success':'Logout Successfully'}, status=HTTP_200_OK)
        except Exception as e:
             return Response({'error':str(e)}, status=HTTP_500_INTERNAL_SERVER_ERROR)  

class ProductsView(APIView):
    # permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            products = Products.objects.all()
            data = ProductsSerializer(products, many=True).data
            return Response({'products': data, 'message': 'retrieved successfully'}, status=HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=HTTP_500_INTERNAL_SERVER_ERROR)
