#include<bits/stdc++.h>
using namespace std;

int main()
{
   int n,x;
   cin>>n;
   unordered_map<int,int >vc;
   vector<int >vcc(n,0);
   for(int i=0;i<n;i++)
   {
    cin>>x;
    vc.insert({x,i+1});
   }
   for(int i=0;i<n;i++)
   {
    // vcc.push_back(i.second);
    cout<<vc[i+1]<<" ";
   }
   
}
