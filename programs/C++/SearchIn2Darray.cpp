#include <iostream>
#include <vector>
using namespace std;

// Each row is sorted, and starts after the previous row ends.
class Solution {
public:
    bool searchMatrix(vector<vector<int>>& matrix, int target) {
        int m=matrix.size();
        int n=matrix[0].size();
        //start of flattened matrix
        int low=0;
        //end of flat matrix
        int high=m*n-1;
        while (low<=high){
            int mid=(low+high)/2;
            int row=mid/n;
            int col=mid%n;
            if (matrix[row][col]==target){
                return true;
            }
            else if (target > matrix[row][col]){
                low=mid+1;
            }
            else{
                high=mid-1;
            }
        }
        return false;
    }
};

int main() {
    vector<vector<int>> matrix = {{1, 4, 7}, {9, 12, 15}, {20, 22, 30}};
    Solution solution;
    cout << boolalpha;
    cout << solution.searchMatrix(matrix, 12) << endl;  // true
    cout << solution.searchMatrix(matrix, 13) << endl;  // false
}
