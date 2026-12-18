import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import norm
import math

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import cross_validate
from sklearn.metrics import mean_squared_error, r2_score

from sklearn.linear_model import RidgeCV
from sklearn.linear_model import Lasso
from sklearn.model_selection import GridSearchCV
from sklearn.linear_model import ElasticNetCV

from xgboost.sklearn import XGBRegressor
from sklearn.ensemble import VotingRegressor

from mlxtend.regressor import StackingRegressor

from sklearn.neural_network import MLPRegressor


path="D:\\personal\\Desktop\\BUPT\\基于大数据的机器学习\\房价预测\\houseprice-dataset\\"
trainDataFile=path+"train.csv"
testDataFile=path+"test.csv"

class HousePrice:
    def __init__(self):
        self.trainDataFile=trainDataFile
        self.testDataFile=testDataFile
        
    def loadTrainData(self):
        self.df_train= pd.read_csv(trainDataFile)
        self.train = pd.read_csv(self.trainDataFile)
        self.test=pd.read_csv(self.testDataFile)
        
    def DisplayTrainDataInfo(self):
        print("Number of Columns: {}".format(len(self.df_train.columns)))
        print("the column names: ")
        print(self.df_train.columns)
        print("the Numner of rows: {}".format(len(self.df_train.index)))
        print("the index of rows: ")
        print(self.df_train.index)
        print("the first and the last row are: ")
        rLable=np.array([0,1459])
        print(self.df_train.loc[rLable])

        
    def DisplayPriceDistribution(self):
        print("the statistical features: ")
        statisticalFeature=self.df_train['SalePrice'].describe()
        print(statisticalFeature)
        fig = sns.histplot(self.df_train['SalePrice'], kde=True, color='b')
        fig.set_title("the distribution of house price")  
        yticks=fig.get_yticks()
        numOfYticks=len(yticks)
        y1=0
        n2=int(numOfYticks/4)
        y2=yticks[n2]
        y3=yticks[numOfYticks-7]
        
        mean_v=statisticalFeature['mean']  
        fig.axvline(mean_v,c='r')
        fig.text(mean_v,y2, 'mean')

        low25=statisticalFeature['25%']
        fig.axvline(low25)
        fig.text(low25, y1,'25%')
               
        low50=statisticalFeature['50%']
        fig.axvline(low50)
        fig.text(low50, y1,'50%')
        
        low75=statisticalFeature['75%']
        fig.axvline(low75)
        fig.text(low75, y1,'75%')
        
        #fig.text(low75*2,y3,statisticalFeature)
        
        #偏度
        skew=self.df_train['SalePrice'].skew()
        kurt=self.df_train['SalePrice'].kurt()

        print("unbiased skew: {0:.2f};  unbidased kurtosis: {1:.2f}".format(skew,kurt))
        
    def DisplayCorrelations(self):
        numeric_df = self.df_train.select_dtypes(include=[np.number])
        corrmat = numeric_df.corr()
        mask = np.zeros_like(corrmat, dtype=bool)
        mask[np.triu_indices_from(mask)] = True
        f, ax = plt.subplots(figsize=(10,10))
        sns.heatmap(corrmat, mask=mask, cmap='coolwarm', center=0,
                    square=True, linewidths=.2, cbar_kws={"shrink": .8})
        plt.show()
        
    def FindLargeCorrForPrice(self, num):
        k = num
        numeric_df = self.df_train.select_dtypes(include=[np.number])
        corrmat = numeric_df.corr()
        cols = corrmat.nlargest(k, 'SalePrice')['SalePrice'].index
        cm = np.corrcoef(numeric_df[cols].values.T)
        mask = np.zeros_like(cm, dtype=bool)
        mask[np.triu_indices_from(mask)] = True
        f, ax = plt.subplots(figsize=(8,6))
        sns.heatmap(cm, mask=mask, annot=True, fmt='.2f', cmap='coolwarm',
                    vmax=1, vmin=-1, square=True, linewidths=.2,
                    annot_kws={'size':12},
                    yticklabels=cols.values, xticklabels=cols.values)
        plt.show()
   
    def DisplayOverallQualAndPrice(self):
        var='OverallQual'
        data=pd.concat([self.df_train['SalePrice'],self.df_train[var]],axis=1)
        f,ax=plt.subplots(figsize=(8,6))
        fig = sns.boxplot(x=var,y='SalePrice',data=data)
        fig.axis(ymin=0,ymax=800000);
        fig.set_title("the correlation between OveralQuality and Price")
       
    def DisplayGrLiveAreaAndPrice(self):
        var='GrLivArea'
        data=pd.concat([self.df_train['SalePrice'],self.df_train[var]],axis=1)
        f,ax=plt.subplots(figsize=(8,6))
        ax.set_xlabel("GrLivArea")
        ax.set_ylabel("SalePrice")
        ax.set_ylim(0,800000)       
        ax.set_title("the correlation between OveralQuality and Price")        
        ax.scatter(data[var],data['SalePrice'])         

    def DisplayYearBuiltAndPrice(self):
        var='YearBuilt'
        data=pd.concat([self.df_train['SalePrice'],self.df_train[var]],axis=1)
        f,ax=plt.subplots(figsize=(20,8))
        fig = sns.boxplot(x=var,y='SalePrice',data=data)
        fig.axis(ymin=0,ymax=800000);
        plt.xticks(rotation=90)
        fig.set_title("the correlation between OveralQuality and Price")
        ax.text(0,700000,"In long term, Price increase slowly; In short term, like 50 years, price change very slightly")
        ax.text(0,600000,"the price of the houses built in the same year obey normal distibution")
        
    def DeleteAbnormalItems(self):
        total=self.df_train.isnull().sum().sort_values(ascending=False)
        percent = (self.df_train.isnull().sum()/self.df_train.isnull().count()).sort_values(ascending=False)
        missing_data=pd.concat([total,percent],axis=1,keys=['Total','Percent'])
        print("missing data information: column name, total N/A, percentage ")
        print(missing_data[missing_data.Total>0])
        
        #缺失数据清洗
        #delete the columns in which data is missed
        print("\ndeleting the columns and rows with missing data")
        self.df_train = self.df_train.drop((missing_data[missing_data.Total>1]).index, axis=1)
        #delet the row in which Electrical column is missed
        self.df_train = self.df_train.drop(self.df_train.loc[self.df_train['Electrical'].isnull()].index)
        (rowNum,colNum)=self.df_train.shape
        print("after data cleaning, the table has {} rows and {} columns".format(rowNum,colNum))
        numberOfMissingData=self.df_train.isnull().sum().max()
        print("the number of missing data is {}".format(numberOfMissingData))        
        
        #deal with outlier
        #Id = 1299 and Id = 524 are GrLivArea outlier, larger area and lower price
        GrLivAreaOutlier=self.df_train.sort_values(by='GrLivArea',ascending=False)[:2]
        print("\nthe outliers with respect to GrLivArea are :")
        numMissing=GrLivAreaOutlier.shape[0]
        rowId=[]
        for i in range(numMissing):
            print("Id: {}, GrLivArea: {}, SalePrice: {}".format(GrLivAreaOutlier.iloc[i]['Id'],GrLivAreaOutlier.iloc[i]['GrLivArea'],GrLivAreaOutlier.iloc[i]['SalePrice']))
            rowId.append(GrLivAreaOutlier.iloc[i]['Id'])
        for Id in rowId:
            print("deleting row with Id = {}".format(Id))
            self.df_train=self.df_train.drop(self.df_train[self.df_train['Id'] == Id].index)
        
        #Id= 333 is TotalBsmtSF outlier, larger area with lower price
        
        TotalBsmtSFOutlier=self.df_train.sort_values(by='TotalBsmtSF',ascending=False)[:1]        
        print("the outliers with respect to TotalBsmtSF are :")
        print(TotalBsmtSFOutlier[['Id','TotalBsmtSF','SalePrice']])
        
        numMissing=TotalBsmtSFOutlier.shape[0]
        rowId=[]
        for i in range(numMissing):
            rowId.append(TotalBsmtSFOutlier.iloc[i]['Id'])
        for Id in rowId:
            print("deleting row with Id = {}".format(Id))
            self.df_train=self.df_train.drop(self.df_train[self.df_train['Id'] == Id].index)        
        
        (rowNum,colNum)=self.df_train.shape
        print("after deleting outlier, the table has:\n {} rows and {} columns".format(rowNum,colNum))
        
    def NormalDistributionTest(self):
        
        fig1=plt.figure("Normal Distribution Verification by rectangular diagram")
        ax1=fig1.add_subplot(121)
        sns.histplot(self.df_train['SalePrice'], kde=True, ax=ax1)
        ax1.set_title("rectanguler diagram")
        
        fig2=plt.figure("Normal Distribution Verification by Q-Q")     
        ax2=fig2.add_subplot(121)
        res=stats.probplot(self.df_train['SalePrice'],plot=ax2)
        ax2.set_title("Q-Q probability diagram")
        
        #对数变换后的直方图和Q-Q概率图
        data=np.log1p(self.df_train['SalePrice'])
        ax3=fig1.add_subplot(122)
        sns.histplot(data, kde=True, ax=ax3)
        ax3.set_title("rectanguler diagram after log transform")
        ax4=fig2.add_subplot(122)
        res=stats.probplot(data,plot=ax4)
        ax4.set_title("Q-Q probability diagram after log transform")        
 
    def HeteroscedasticityAndHomoscedasticity(self):
        plt.figure(figsize=(6, 5))
        ax1 = sns.residplot(x=self.df_train['GrLivArea'], y=self.df_train['SalePrice'], lowess=True)
        ax1.set_title("Heteroscedasticity")
        ax1.set_xlabel("GrLivArea")
        ax1.set_ylabel("SalePrice")
        plt.tight_layout()
        plt.show()

        grLivArea_log = np.log1p(self.df_train['GrLivArea'])
        salePriceLog = np.log1p(self.df_train['SalePrice'])

        plt.figure(figsize=(6, 5))
        ax2 = sns.residplot(x=grLivArea_log, y=salePriceLog, lowess=True)
        ax2.set_title("Homoscedasticity")
        ax2.set_xlabel("log(GrLivArea+1)")
        ax2.set_ylabel("log(SalePrice+1)")
        plt.tight_layout()
        plt.show()
    
    def LinearPrediction(self):
        #SalePrice=beta_0+beta_1(GrLivArea)
        self.df_train['GrLivAreaLog']=np.log1p(self.df_train['GrLivArea'])
        self.df_train['SalePriceLog']=np.log1p(self.df_train['SalePrice'])
        
        y_avg=self.df_train['SalePriceLog'].mean()
        x_avg=self.df_train['GrLivAreaLog'].mean()
        
        y_std=self.df_train['SalePriceLog'].std()
        x_std=self.df_train['GrLivAreaLog'].std()
        
        numeric_df = self.df_train.select_dtypes(include=[np.number])
        r_xy = numeric_df.corr().loc['GrLivAreaLog', 'SalePriceLog']
        beta_1=r_xy*(y_std/x_std)
        beta_0=y_avg-beta_1*x_avg
        
        self.df_train['Yhat']=beta_0+beta_1*self.df_train['GrLivAreaLog']
        
        fig = plt.figure(figsize=(8,5))
        ax=plt.gca()
        ax.scatter(self.df_train.GrLivAreaLog,self.df_train.SalePriceLog,c='b')
        ax.plot(self.df_train['GrLivAreaLog'],self.df_train['Yhat'],c='r')
        ax.set_title("linear prediction of SalePrice by GrLivArea")
        
        mse=np.square(self.df_train['SalePriceLog']-self.df_train['Yhat']).mean()
        mseText="MSE:{}".format(mse)
        ax.text(6,13,mseText)
        
        ssr=np.square(self.df_train['Yhat']-y_avg).sum()
        sse=np.square(self.df_train['Yhat']-self.df_train['SalePriceLog']).sum()
        sst=ssr+sse
        CoefficientOfDetermination=ssr/sst
        ax.text(6,13.2,"CoefficientOfDetermination: {}".format(CoefficientOfDetermination))
        plt.show()
    
    #used to process data before creating linear model
    def ViewMissingData(self):
    # 观察训练集和测试集的缺失比例
        sns.set_style('whitegrid')

        # train set
        train_missing = self.train.isnull().mean().sort_values(ascending=False)

        plt.figure(figsize=(13, 3))
        train_missing.plot.bar(color='black')
        plt.axhline(y=0.15, color='r', linestyle='-')   # 改成 15%
        plt.title('Fig1: Missing values average per column: Train set', fontsize=16)
        plt.tight_layout()
        plt.show()

        # test set
        test_missing = self.test.isnull().mean().sort_values(ascending=False)

        plt.figure(figsize=(13, 3))
        test_missing.plot.bar(color='black')
        plt.axhline(y=0.15, color='r', linestyle='-')   # 改成 15%
        plt.title('Fig2: Missing values average per column: Test set', fontsize=16)
        plt.tight_layout()
        plt.show()
        
    def CombineTrainAndTestDataSet(self):
        #P1.25 合并训练集和测试集
        self.rows_train = self.train.shape[0]
        rows_test = self.test.shape[0]
        self.train_label = self.train['SalePrice'].to_frame()
        self.combined = pd.concat((self.train, self.test), sort=False).reset_index(drop=True)
        self.combined.drop(['SalePrice'], axis=1, inplace=True)
        self.combined.drop(['Id'], axis=1, inplace=True)
        print("Rows in Train : {}".format(self.rows_train))
        print("Rows in Test : {}".format(rows_test))
        print("合并后的数据集维度 :",self.combined.shape)
        
    def ClearFeatruesWithHighDataMissingRatio(self):
        #P1.26 109~110
        self.combined2=self.combined.dropna(thresh=len(self.combined)*0.85, axis=1)
        print('从合并集中删除了',self.combined.shape[1]-self.combined2.shape[1], '个特征，丢失率大于85%')
    
    def ViewFeatruesWithHighDataMissingRatio(self):
        print("\n 删除了丢失过高的特征后，数据丢失情况: ")

        allna = (self.combined2.isnull().sum() / len(self.combined2))
        allna = allna.drop(allna[allna == 0].index).sort_values(ascending=True)

        plt.figure(figsize=(8, 5))
        allna.plot.barh(color='purple')
        plt.title('Fig3: Missing values average per column', fontsize=16, weight='bold')
        plt.tight_layout()
        plt.show()
        
    def ClassifyFeaturesWithMissingData(self):
    # P1.27
        missing_cols = [
            'GarageType', 'GarageFinish', 'GarageQual', 'GarageCond', 'GarageYrBlt',
            'BsmtFinType2', 'BsmtFinType1', 'BsmtCond', 'BsmtQual', 'BsmtExposure',
            'MasVnrArea', 'MasVnrType', 'Electrical', 'MSZoning', 'BsmtFullBath',
            'BsmtHalfBath', 'Utilities', 'Functional', 'Exterior1st', 'BsmtUnfSF',
            'Exterior2nd', 'TotalBsmtSF', 'GarageArea', 'GarageCars', 'KitchenQual',
            'BsmtFinSF2', 'BsmtFinSF1', 'SaleType'
        ]

        # 只保留当前 still 存在于 combined2 里的列
        existing_cols = [col for col in missing_cols if col in self.combined2.columns]

        self.Missing = self.combined2[existing_cols]

        Missing_cat = self.Missing.select_dtypes(include='object')
        Missing_num = self.Missing.select_dtypes(exclude='object')

        print('共计 :', Missing_cat.shape[1], '个类别特征有缺失值')
        print('共计 :', Missing_num.shape[1], '个数值特征有缺失值')
        print("the features of catalog type with data missing are :")
        Missing_cat1 = Missing_cat.isnull().sum().to_frame().sort_values(by=[0])
        print(Missing_cat1)

        # 顺手打印哪些列已经被前面删除了
        removed_cols = [col for col in missing_cols if col not in self.combined2.columns]
        if len(removed_cols) > 0:
            print("\n这些原计划检查的列已经不存在于 combined2 中：")
            print(removed_cols)
        
    def FillMissingData(self):
        # P1.28 补全缺失数据

        # GarageYrBlt 为数值特征，用中位数 1980 补全
        if "GarageYrBlt" in self.combined2.columns:
            self.combined2["GarageYrBlt"] = self.combined2["GarageYrBlt"].fillna(1980)

        # 对于缺失数量少的分类特征，用前一个非缺失值填充
        ffill_cols = [
            'Electrical', 'SaleType', 'KitchenQual', 'Exterior1st',
            'Exterior2nd', 'Functional', 'Utilities', 'MSZoning'
        ]
        for col in ffill_cols:
            if col in self.combined2.columns:
                self.combined2[col] = self.combined2[col].fillna(method='ffill')

        # 对其他类别特征缺失填 None
        for col in self.combined2.columns:
            if self.combined2[col].dtype == "object":
                self.combined2[col] = self.combined2[col].fillna("None")

        # 对数值型缺失填 0
        for col in self.combined2.columns:
            if self.combined2[col].dtype != "object":
                self.combined2[col] = self.combined2[col].fillna(0)

        print("After filling missing data, check if there exists missing data")
        print(self.combined2.isnull().sum().sort_values(ascending=False).head())
        print("All zeros mean that there is no missing data any more")

    def FindFeaturesWithHighCorrelation(self):
        # 只保留数值型特征，并去掉 Id
        numeric_df = self.train.select_dtypes(include=[np.number]).copy()
        if 'Id' in numeric_df.columns:
            numeric_df = numeric_df.drop(columns=['Id'])

        corrmat = numeric_df.corr()

        # 这里直接按相关性排序，取全部数值特征
        cols = corrmat['SalePrice'].sort_values(ascending=False).index
        cm = numeric_df[cols].corr()

        print("\n the features pairs with correlation coefficient greater than 0.8")
        for i in range(len(cols)):
            for j in range(len(cols)):
                if i < j and cm.iloc[i, j] > 0.8:
                    print(str(cols[i]) + '与' + str(cols[j]) + '相关性 ={:.2f}'.format(cm.iloc[i, j]))

        return cm, cols.values
    
    def ViewFeaturesWithHighCorrelation(self, cm, labels):
        mask = np.zeros_like(cm, dtype=bool)
        mask[np.triu_indices_from(mask)] = True

        plt.figure(figsize=(18, 10))
        ax = sns.heatmap(
            cm,
            mask=mask,
            annot=True,
            fmt='.1f',
            cmap='coolwarm',
            vmax=1,
            vmin=-1,
            square=True,
            linewidths=.2,
            annot_kws={'size': 9},
            yticklabels=labels,
            xticklabels=labels,
            cbar_kws={"shrink": .8}
        )

        plt.xticks(fontsize=12, rotation=90)
        plt.yticks(fontsize=12, rotation=0)
        ax.set_title("Fig4: Features highly related")
        plt.tight_layout()
        plt.show()
    
    def DeleteFeaturesWithHighCorrelation(self):
        # P1.30 删除特征列（高度相关或单一取值超过85%）
        print("\n Deleting the Highly correlated features and the features\
              with highly repeated value")
        self.combined3 = self.combined2.drop(['TotRmsAbvGrd', 'GarageCars', '1stFlrSF' ,'GarageYrBlt'], axis=1)
        ## 不删除高相关特征
        ## self.combined3 = self.combined2.copy()
        #  删除单一取值重复率超过85%的特征
        drop_col = []
        columns=self.combined3.columns
        for col in columns:
            percent = self.combined3.groupby(col)[col].value_counts().max()/self.combined3.shape[0]
            if percent > 0.85:
                print('{0} , {1:.4f}'.format(col,(percent)))
                drop_col.append(col)
        self.combined3 = self.combined3.drop(drop_col, axis=1)
        print("the data shape after deleting the features highly correlated or with highly repeated value")
        print(self.combined3.shape)
        
    def NumericFeatureToCatalogFeature(self):
        
        print("\n change numeric features, such as month, into catalog features")
        # P1.31 数值型转类别型
        self.combined3[['MoSold','MSSubClass','YrSold']]= self.combined3[['MoSold','MSSubClass','YrSold']].astype(str)
    
    def OneHotCoding(self):
        # P1.32 One-Hot 编码
        print("\n One-hot codin for catalog features")
        self.combined_new=pd.get_dummies(self.combined3)
        print("数据集编码前的维度：",self.combined3.shape)
        print("数据集编码后的维度：",self.combined_new.shape)
        print("数据集新增了 ",self.combined_new.shape[1]- self.combined3.shape[1], '个编码特征')
        
    def LogTransformForNormalDistribution(self):
        print("\n perform log transform:")
        # P1.33 对数变换，正态分布调整
        cols = ['GrLivArea','TotalBsmtSF','GarageArea','LotArea',
                'YearBuilt','YearRemodAdd','BsmtFinSF1','BsmtUnfSF']
        for col in cols:
            self.combined_new[col] = np.log1p(self.combined_new[col])
        self.train_label['SalePrice'] = np.log1p(self.train_label['SalePrice'])
        
    def DataSetDivisionAndNormalization(self):
        # P1.34 合并集拆分为训练集与测试集
        print("\n divide combined3 into train and test set")
        train = self.combined_new[:self.rows_train] 
        self.test = self.combined_new[self.rows_train:] 
        #print(train.shape)
        #print(test.shape)
        #print(self.train_label.shape)
        
        # P1.35 训练集进一步划分为训练与验证两部分
        from sklearn.model_selection import train_test_split
        print("divide trian set into train and verify set")
        x=train
        y=np.array(self.train_label)
        x_train, x_val, y_train, y_val = train_test_split(x, y, test_size = .33, random_state=0)
        # x       (1460,199), y       (1460,1)
        # x_train (978,199),  y_train (978,1)  训练集
        # x_val   (482,199),  y_val   (482,1)  验证集
        
        # P1.36 标准化训练集、验证集与测试集
        from sklearn.preprocessing import RobustScaler
        print("normalize train-set, verify-set and test-set")
        scaler= RobustScaler()
        #used to save train set
        self.x_train = scaler.fit_transform(x_train)
        self.y_train=y_train
        
        #used to save verify set
        self.x_val = scaler.transform(x_val)
        self.y_val=y_val
        
        #used to save the original train set
        self.X_train= scaler.transform(train)
        
        #use to save the original test set
        self.X_test= scaler.transform(self.test)
        
        print("Pre-processing Done!!!!")
        print("train set x:",self.x_train.shape,'y:',self.y_train.shape)
        print("verify set x:",self.x_val.shape,'y:',self.y_val.shape)
        print("test set x:",self.X_test.shape)
    
    #used for creating linear model
    def LinearRegression(self):
        # P1.37 线性回归模型
        lr_mod = LinearRegression().fit(self.x_train, self.y_train)
        y_train_pred = lr_mod.predict(self.x_train)
        y_val_pred = lr_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        lr_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.lr_mod=lr_mod
        self.lr_mod_result=lr_mod_result
        self.model_result.append(lr_mod_result)
        
        """
        for lr_mod y=w*x+b, where w=lr_mod.coef_ (1,199)
                                  b=r_mod.intercept (1,1)
                                  x (1,199)
                                  y=w.dot(x)+b
                                  min(||X_w-y||^2) X_w = w.dot(x)+b
        
        """
    def RidgeRegression(self):
        # P1.38 岭回归模型
        ridge_mod = RidgeCV().fit(self.x_train, self.y_train)
        y_train_pred = ridge_mod.predict(self.x_train)
        y_val_pred = ridge_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        ridge_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.ridge_mod=ridge_mod
        self.ridge_mod_result=ridge_mod_result
        self.model_result.append(ridge_mod_result)
        
    def LassoRegression(self):
        # P1.39 Lasso回归模型
        parameters = {'alpha':[0.0001,0.0009,0.001,0.002,0.003,0.01,0.1,1,10,100]}
        lasso = Lasso(max_iter=30000)
        lasso_cv = GridSearchCV(lasso, parameters, cv=10)
        lasso_cv.fit(self.x_train,self.y_train)
        print('最佳 alpha 参数取值: ',lasso_cv.best_params_)
        lasso_mod = Lasso(alpha = lasso_cv.best_params_['alpha'],max_iter=30000)
        lasso_mod.fit(self.x_train,self.y_train)
        y_train_pred = lasso_mod.predict(self.x_train)
        y_val_pred = lasso_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        lasso_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.lasso_mod=lasso_mod
        self.lasso_mod_result=lasso_mod_result
        self.model_result.append(lasso_mod_result)
        
    def CheckTheMostImportantFeatureByLasso(self):
        # P1.40 查看 Lasso 回归模型中对房价影响最大的特征
        coefs = pd.Series(self.lasso_mod.coef_, index = self.combined_new.columns)
        imp_coefs = pd.concat([coefs.sort_values().head(10),
                             coefs.sort_values().tail(10)])
        f,ax=plt.subplots(1,1,figsize=(10,8))
        imp_coefs.plot(kind = "barh", color='yellowgreen')
        ax.set_xlabel("Lasso coefficient", weight='bold')
        #plt.xlabel()
        ax.set_title("Fig5: Feature importance in the Lasso Model", weight='bold')
        plt.show()
        print("Lasso 保留了 ",sum(coefs != 0), "个重要特征，舍弃了 ", sum(coefs == 0)," 个非重要特征")

    def ElasticNetCV(self):
        # P1.41 ElasticNet回归模型
        alphas = [10,1,0.1,0.01,0.001,0.002,0.003,0.004]
        l1ratio = [0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.95, 0.99, 1]
        elastic_cv = ElasticNetCV(cv=5, max_iter=int(1e7), alphas=alphas, l1_ratio=l1ratio)
        elastic_mod = elastic_cv.fit(self.x_train, self.y_train.ravel())
        print("模型最优alpha参数：{0}，最优l1ratio参数：{1}".format(elastic_mod.alpha_, elastic_mod.l1_ratio_))
        y_train_pred = elastic_mod.predict(self.x_train)
        y_val_pred = elastic_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        elastic_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.elastic_mod=elastic_mod
        self.elastic_mod_result=elastic_mod_result
        self.model_result.append(elastic_mod_result)
    
    def EXGBRegressor(self):
        # P1.42 XGBRegressor 回归模型
        xgbr_mod = XGBRegressor(objective ='reg:squarederror')
        xgbr_mod.fit(self.x_train,self.y_train)
        y_train_pred=xgbr_mod.predict(self.x_train)
        y_val_pred=xgbr_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        xgbr_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.xgbr_mod=xgbr_mod
        self.xgbr_mod_result=xgbr_mod_result
        self.model_result.append(xgbr_mod_result)
     
    def VotingRegressor(self):
        # P1.43 VotingRegressor 投票回归模型
        vote_reg = VotingRegressor([('Ridge', self.ridge_mod), 
                                    ('Lasso', self.lasso_mod), 
                                    ('Elastic', self.elastic_mod),
                                    ('XGBRegressor',self.xgbr_mod)])
        vote_mod = vote_reg.fit(self.x_train, self.y_train.ravel())
        y_train_pred = vote_mod.predict(self.x_train)
        y_val_pred = vote_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        vote_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.vote_mod=vote_mod
        self.vote_mod_result=vote_mod_result
        self.model_result.append(vote_mod_result)
    
    def StackingRegressor(self):
        # P1.44 StackingRegressor 层叠回归模型
        stack_reg = StackingRegressor(regressors=[self.ridge_mod, self.lasso_mod, self.elastic_mod, self.vote_mod], 
                           meta_regressor=self.xgbr_mod, use_features_in_secondary=True)
        stack_mod=stack_reg.fit(self.x_train, self.y_train.ravel())
        y_train_pred=stack_mod.predict(self.x_train)
        y_val_pred=stack_mod.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        stack_mod_result={'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
       
        self.stack_mod=stack_mod
        self.stack_mod_result=stack_mod_result
        self.model_result.append(stack_mod_result)
        
    def MLPRegressor(self):
        '''
        data1 = np.array(data_)
        print(data1)
        X = data1[:, 0:2]
        Y = data1[:, 2]
        scaler = StandardScaler() # 标准化转换
        scaler.fit(X)  # 训练标准化对象
        X = scaler.transform(X)   # 转换数据集
        '''
        clf = MLPRegressor(activation="tanh",
                           solver='lbfgs',
                           ## 原始参数
                           ## alpha=1e-5, 
                           ## hidden_layer_sizes=(50,20), 
                           ## max_iter=20000,
                           ## 非过拟合设置
                           alpha=0.001,
                           hidden_layer_sizes=(50,20),
                           max_iter=300,
                           ## 过拟合设置
                           ## alpha=1e-8,
                           ## hidden_layer_sizes=(200,100,50),
                           ## max_iter=20000,
                           batch_size=20,
                           random_state=1)
        #max_iter = 300,R2 of Verify Set = 0.90
        #clf.fit(X,Y)
        clf.fit(self.x_train,self.y_train.ravel())
        
        y_train_pred = clf.predict(self.x_train)       
        y_val_pred = clf.predict(self.x_val)
        RMSE_train = math.sqrt(mean_squared_error(self.y_train, y_train_pred))
        RMSE_val = math.sqrt(mean_squared_error(self.y_val, y_val_pred))
        r2_train = r2_score(self.y_train, y_train_pred)
        r2_val = r2_score(self.y_val, y_val_pred)
        mlp_mod_result = {'RMSE_train':RMSE_train, 'RMSE_val':RMSE_val, 'r2_train':r2_train, 'r2_val':r2_val}
        print("训练集均方根误差：{0:.2f}，训练集决定系数：{1:.2f}".format(round(RMSE_train,2),round(r2_train,2)))
        print("验证集均方根误差：{0:.2f}，验证集决定系数：{1:.2f}".format(round(RMSE_val,2),round(r2_val,2)))
        self.mlp_mod=clf
        self.mlp_mod_result=mlp_mod_result
        self.model_result.append(mlp_mod_result)
        

    
    def ModelCompare(self):
        # P1.45 七种回归模型比较
        '''
        #model_result=[lr_mod_result, ridge_mod_result, lasso_mod_result, elastic_mod_result,
                      xgbr_mod_result, vote_mod_result, stack_mod_result]
        xx = ['Linear','Ridge','Lasso','ElasticNet','XGBoost','Voting','Stacking']
        '''
        xx = ['Linear','Ridge','Lasso','ElasticNet','XGBoost','Voting','Stacking']
        y1 = []
        y2 = []
        y3 = []
        y4 = []
        for model in self.model_result:
            y1.append(model['RMSE_train'])
            y2.append(model['RMSE_val'])
            y3.append(model['r2_train'])
            y4.append(model['r2_val'])
        fig,ax=plt.subplots()
        ax.set_title("Fig6: Comparasion of models")
        plt.xticks(fontsize=14)
        plt.yticks(fontsize=14)
        plt.plot(xx, y1, color='green', marker='o', linestyle='dashed', linewidth=1, markersize=6, label='RMSE_train')
        plt.plot(xx, y2, color='blue', marker='o', linestyle='dashed', linewidth=1, markersize=6, label='RMSE_val')
        plt.plot(xx, y3, color='black', marker='o', linestyle='solid', linewidth=2, markersize=8, label='R2_train')
        plt.plot(xx, y4, color='red', marker='o', linestyle='solid', linewidth=2, markersize=8, label='R2_val')
        plt.legend(loc='center', fontsize=15);
        plt.show()
        
    def ExploreData(self):
        #p1.1~p1.23

        
        #train data info
        self.DisplayTrainDataInfo()
        
        #tatistical characteristics of the house price data in train data set
        self.DisplayPriceDistribution()
        
        #Display correlation between columns by correlation matrix
        self.DisplayCorrelations()
        
        #show the top mostly related 10 columns with price
        self.FindLargeCorrForPrice(10)
        
        #show the corralation between overal Qaulity and Price
        self.DisplayOverallQualAndPrice()
    
        #show the corralation between General Living Area and Price
        self.DisplayGrLiveAreaAndPrice()    
    
        #show the corralation between YearBuilt and Price
        self.DisplayYearBuiltAndPrice()    
        
        #deal with abnormal data (missing, outlier)
        self.DeleteAbnormalItems() #this step must be performed before the following procedures
        
        #normal distibution test
        self.NormalDistributionTest()
        
        #test the Heteroscedasticity And Homoscedasticity of SalePricewith respect to GrLivArea 
        self.HeteroscedasticityAndHomoscedasticity()
        
        #linear prediction of sale price vs GrLivArea
        self.LinearPrediction()
            
    
    
    def PreProcessing(self):
        #P1.24
        print("\n step 1: 观察数据丢失情况")
        self.ViewMissingData()
        
        #P1.25
        print("\n step 2: 合并训练集和测试集，以便于同步做特征工程处理")
        self.CombineTrainAndTestDataSet()
        
        #P1.26
        print("\n step 3: 丢弃数据丢失过高的特征")
        self.ClearFeatruesWithHighDataMissingRatio()
        self.ViewFeatruesWithHighDataMissingRatio()
        
        #p1.27
        print("\n step 4: 剩下有少量数据丢失的特征分类处理")
        self.ClassifyFeaturesWithMissingData()
        
        #p1.28
        print("\n step 5: 丢失数据填充")
        self.FillMissingData()
        
        #P1.29
        print("\n step 6: 找到高度相关的特征和取值单一的特征")
        corr_matrix,labels=self.FindFeaturesWithHighCorrelation()
        self.ViewFeaturesWithHighCorrelation(corr_matrix,labels)
        
        # P1.30 删除特征列（高度相关或单一取值超过85%）
        print("\n step 7: 删除上述高度相关的特征，之后删除取值单一的特征")
        self.DeleteFeaturesWithHighCorrelation()
        
        # P1.31 数值型转类别型
        print("\n step 8: 部分取值为数值，含义为类型的特征转成分类属性")
        self.NumericFeatureToCatalogFeature()

        # P1.32 One-Hot 编码
        print("\n step 9: 对分类属性进行One-Hot编码")
        self.OneHotCoding()
        
        #P1.33
        print("\n step 10: 对部分数值特征进行对数变换，使之更接近正太分布")
        self.LogTransformForNormalDistribution()
        
        #1.34~1.36
        print("\n step 11: 数据集分类成训练集、验证集和测试集，并完成规范化处理")
        self.DataSetDivisionAndNormalization()
        
        
        

    def RegressiveModel(self):
        print("\n Regression by models")
        self.model_result = []
        #p1.37
        print("\n model 1: linear Regression")
        self.LinearRegression()
        
        #p1.38
        print("\n model 2: RidgeCV Regression")
        self.RidgeRegression()
        
        # P1.39 
        print("\n model 3: Lasso Regression")
        self.LassoRegression()
        #P1.40
        self.CheckTheMostImportantFeatureByLasso()
        
        print("\n model 4: ElasticNetCV")
        #p1.41
        self.ElasticNetCV()
        
        print("\n model 5: XGBoost")
        #p1.42
        self.EXGBRegressor()            
        
        print("\n model 6: VotingRegressor")
        #p1.43
        self.VotingRegressor()   
        
        print("\n model 7: Stacking")
        #p1.44
        self.StackingRegressor()            
        
        print("\n model comparison")
        #P1.45
        self.ModelCompare()
        
    def ApplyVotingModel(self):
        # P1.46 应用投票回归模型到测试集
        
        vote_pred = self.vote_mod.predict(self.X_test)
        vote_pred = np.expm1(vote_pred)
        final_submission = pd.DataFrame({
                "Id": self.test.index+1,
                "SalePrice": vote_pred
            })
        final_submission.to_csv(path+"final_submission.csv", index=False)
        print("\n the price of first 5 Houses in test set are: ")
        print(final_submission.head())
        
        # P1.47 投票回归模型的房价预测效果对比
        x_var = 'type'
        train_true = np.expm1(self.train_label['SalePrice'])
        train_pred = self.train_label
        train_pred['SalePrice'] = np.expm1(self.vote_mod.predict(self.X_train))
        test_pred = final_submission['SalePrice']
        train_true = pd.DataFrame(train_true)
        train_true['type'] = 'train_true'
        train_pred = pd.DataFrame(train_pred)
        train_pred['type'] = 'train_pred'
        
        
        test_pred = pd.DataFrame(test_pred)
        test_pred['type'] = 'test_pred'
        compare_data = pd.concat((train_true, train_pred, test_pred), sort=False).reset_index(drop=True)
        f, ax = plt.subplots(figsize=(6, 4))
        ax.set_title("Fig7: Aplly Voting model on Train and Test data")
        fig = sns.boxplot(x=x_var, y='SalePrice', data=compare_data)
        plt.xticks(fontsize = 14)
        plt.yticks(fontsize = 14)
        ax.set_xlabel('')
        plt.ylabel('SalePrice',fontsize = 14)
        fig.axis(ymin=0, ymax=800000);
        plt.show()
        
        
        


def main():
    print("\n Create an instance of HousePrice")
    myHousePrice=HousePrice()
    
    #initialize and load train data
    print("\n initialize and Load data")
    myHousePrice.loadTrainData()
    
    #p1.1 ~ p1.23
    print("\n study the data set")
    myHousePrice.ExploreData()
    
    #P1.24 ~ P1.36
    print("\n processing data set for model trainning")
    myHousePrice.PreProcessing()

    #P1.37 ~ P1.
    print("\n Using 7 types of regressor")
    myHousePrice.RegressiveModel()
        
    print("\n Aplly Voting model to test data")
    #P1.46
    myHousePrice.ApplyVotingModel()
    
    print("\n Test by Multiple layers Perception")    
    #test by Multi-layers Perception
    myHousePrice.MLPRegressor()       
    
        

    

if __name__ == '__main__':
    main()
    