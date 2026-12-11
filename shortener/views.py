from django.shortcuts import render, get_object_or_404, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import ShortURL, URLClick
from .serializers import ShortURLSerializer, RegisterSerializer, URLClickSerializer
from .utils import generate_short_code

from django.utils import timezone
from django.db.models import F
from django.http import HttpResponseGone

# Create your views here.

class CreateShortURLView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = ShortURLSerializer(data=request.data)
        if serializer.is_valid():
            custom_code = serializer.validated_data.get('short_code')

            if custom_code:
                short_url = serializer.save(user=request.user)

            else:
                for _ in range(5):
                    short_code = generate_short_code()
                    if not ShortURL.objects.filter(short_code = short_code).exists():
                        short_url = serializer.save(short_code = short_code, user=request.user)
                        break
                else:
                    return Response(
                        {"error":"Could not generate a unique short code. Try again."},
                        status = status.HTTP_503_SERVICE_UNAVAILABLE
                    )
            return Response({
                "id" : short_url.id,
                "original_url": short_url.original_url,
                "short_code":short_url.short_code,
                "short_url":f"http://127.0.0.1:8000/{short_url.short_code}"
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, pk=None):
        if pk is not None:
            short_url = get_object_or_404(
                ShortURL, id=pk, user=request.user
            )
            serializer = ShortURLSerializer(short_url)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        short_urls = ShortURL.objects.filter(user=request.user).order_by('-created_at')
        serializer = ShortURLSerializer(short_urls,many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        short_url = get_object_or_404(ShortURL, id = pk, user=request.user)
        short_url.delete()
        return Response({"message":"Short URL deleted successfully."},status = status.HTTP_200_OK)

    def patch(self,request, pk):
        short_url = get_object_or_404(ShortURL, id=pk, user=request.user)
        serializer = ShortURLSerializer(short_url, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    
class RedirectURLView(APIView):
    def get(self, request, short_code):
        short_url = get_object_or_404(ShortURL, short_code=short_code)

        if short_url.expires_at and short_url.expires_at <= timezone.now():
            return HttpResponseGone("This Short URL has expired.")

        URLClick.objects.create(short_url=short_url, referrer=request.META.get('HTTP_REFERER',''), user_agent=request.META.get('HTTP_USER_AGENT',''))
        ShortURL.objects.filter(id = short_url.id).update(
            click_count = F('click_count')+1
        )
        return redirect(short_url.original_url)

class RegisterView(APIView):
    permission_classes = []
    def post(self,request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message" : "User registered successfully",
                "username" : serializer.data['username']
            },status = status.HTTP_201_CREATED)
        return Response(
            serializer.errors,
            status = status.HTTP_400_BAD_REQUEST
        )

class URLAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self,request, pk):
        short_url = get_object_or_404(ShortURL, id=pk, user=request.user)
        clicks = short_url.clicks.order_by('-clicked_at')
        click_serializer = URLClickSerializer(clicks,many=True)
        data = {
            "short_url_id":short_url.id,
            "short_code":short_url.short_code,
            "original_url" : short_url.original_url,
            "total_clicks" : short_url.click_count,
            "clicks" : click_serializer.data
        }
        return Response(data,status=status.HTTP_200_OK)