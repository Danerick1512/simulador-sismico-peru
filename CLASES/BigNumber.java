import java.io.BufferedReader;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;

public class BigNumber {

//====================================================
//====================================================
public static String Filler(String CAD, int N) {
String SS;
   SS = "";
   for(int k=1;k<=N;k++) {
   	   SS = SS + "0";
   }
   return SS + CAD;
}
//====================================================
public static String Suma(String A, String B) {
int T,L1,L2,a,b,c,R,Q;
String S=""; 
    //-----------------------------------
    L1 = A.length();
    L2 = B.length();
    T = (L1<L2?L2:L1);
    S = "";
    R = 0;
    for(int k=T-1;0<=k;k--) {
    	a = (int)(A.charAt(k))-48;
    	b = (int)(B.charAt(k))-48;
    	c = a + b + R;
   	    R = (int)(c/10);
   	    Q = c%10;
    	S = Q + "" + S;
    }
    S = R + "" + S;
    return S;
}
//====================================================
public static void WriteData(String DATAFILE, String CAD) {
FileWriter FW;
   try {
         FW = new FileWriter(DATAFILE);
         FW.write(CAD);
         FW.close();
   }
   catch(IOException E) {
   }
}
//====================================================
public static String ReadData(String DATAFILE) {
FileReader FR;
BufferedReader BR;
String LINE="";
   try {
         FR = new FileReader(DATAFILE);
         BR = new BufferedReader(FR);
         LINE = BR.readLine();
         BR.close();
   }
   catch(IOException E) {
   }
   return LINE;
}
//====================================================
public static void main(String args[]) {
String A,B,C;
int L1,L2;
   A = ReadData("Num1.txt").trim();
   B = ReadData("Num2.txt").trim();
   //-----------------------------------
   L1 = A.length();
   L2 = B.length();
   if(L1<L2) {
      A = Filler(A,L2-L1);
   }
   else if(L2<L1) {
      B = Filler(B,L1-L2);
   }
   else {
   }
   System.out.println(A);
   System.out.println(B);
   //-----------------------------------
   C = Suma(A,B);
   WriteData("Num3.txt",C);
   System.out.println(" " + A);
   System.out.println(" " + B);
   System.out.println("───────────────");
   System.out.println(C);
}
//====================================================
} //class



/*
29		100				24200043		24200032
		829 943 123		24200092

    0 1 2 3 4 5 6 7 8 9 
────────────────────────────────────────
    1 2 8 3 4 6 8 2 3 6
    8 0 0 0 1 8 3 7 2 5
────────────────────────────────────────

         while((LINE=BR.readLine())!=null) {
         }

*/


